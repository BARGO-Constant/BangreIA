from django.contrib import admin
from discussions.models import Discussions
from discussions.models import Conversation
from discussions.models import OTP
# Register your models here.

class admindiscussions(admin.ModelAdmin):
    list_display=('conversation','questions','reponses','image','date_discussions')
    
admin.site.register(Discussions,admindiscussions)



class adminConversation(admin.ModelAdmin):
      list_display=('my_user','titre','date_conversation','mise_a_jour')
      
admin.site.register(Conversation,adminConversation)


class adminotp(admin.ModelAdmin):
    list_display=('user','otp','date_otp')

admin.site.register(OTP,adminotp)