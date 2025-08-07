from django.urls import path
from .views import Adddoctor,GetDoctor,PatchDoctor,PutDoctor,DeleteDoctor

urlpatterns = [
    path("add_doctor/", Adddoctor.as_view(), name="add_doctor"),
    path("view_doctor/", GetDoctor.as_view(), name="get_doctor"),
    path("patch_doctor/<int:id>/", PatchDoctor.as_view(), name="patch_doctor"),
    path("put_doctor/<int:id>/", PutDoctor.as_view(), name="put_doctor"),
    path("delete_doctor/<int:id>/", DeleteDoctor.as_view(), name="delete_doctor")

]
