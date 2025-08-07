from django.shortcuts import render
from rest_framework import status
from rest_framework.views import APIView
from .models import Doctor
from rest_framework.response import Response
from account.authentication import JWTauthentication
from .permissions import IsAdmin, IsUser, IsAdminOrUser
from .serialaizer import DoctorSerializer


class Adddoctor(APIView):
    authentication_classes = [JWTauthentication]
    permission_classes=[IsAdmin]
    def post(self,request):
        name = request.data.get("name")
        special = request.data.get("special")

        doctor = Doctor.objects.create(
            name=name,
            special=special
        )
        doctor.save()
        return Response({
            "message" : "Doctor added successfully !",
            "data" : {
                "doctor_name" : name,
                "special" : special
            }
        })

class GetDoctor(APIView):
    def get(self,request):
        doctor = Doctor.objects.all()
        serializer = DoctorSerializer(doctor, many=True)
        return Response(serializer.data)


class PatchDoctor(APIView):
    authentication_classes=[JWTauthentication]
    permission_classes=[IsAdmin]
    def patch(self,request,id):
        try:
            doctor = Doctor.objects.get(id=id)
        except Doctor.DoesNotExist:
            return Response({"message":"Doctor does not exist"})
        
        serializer = DoctorSerializer(doctor, partial=True, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)



class PutDoctor(APIView):
    authentication_classes=[JWTauthentication]
    permission_classes=[IsAdmin]
    def put(self,request,id):
        try:
            doctor = Doctor.objects.get(id=id)
        except Doctor.DoesNotExist:
            return Response({"message":"Doctor does not exist"}, status=400)
        
        serializer = DoctorSerializer(doctor, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)



class DeleteDoctor(APIView):
    authentication_classes=[JWTauthentication]
    permission_classes=[IsAdmin]
    def delete(self,request):
        id = request.data.get("id")
        if not id:
            return Response({"Message": "Blog id not provided"})
        try:
            blog = Doctor.objects.get(id=id)
            blog.delete()
            return Response({'message': 'Blog deleted successfully'}, status=200)
        except:
            return Response({"message":"User invalid"})
