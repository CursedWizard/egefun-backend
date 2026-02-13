from django.contrib import admin
from django.http.request import HttpHeaders, HttpRequest
from django.template.response import TemplateResponse
from .models import CommaTask, ChooseTask, StringOption, BinaryTask
from wait_queue.wait_queue import queue


class ChooseTaskAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    search_fields = ['id', 'options__option']
    list_filter = ('subject',)
    list_display = ('__str__', 'subject', 'answer_number', 'text_len')

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        """
        Constructs ManyToMany fields
        """
        # Ignore them
        if db_field.verbose_name != "options" and db_field.verbose_name != "answers":
            return super().formfield_for_manytomany(db_field, request, **kwargs)

    def change_view(self, request: HttpRequest, object_id, form_url='', extra_context=None):
        """
        Augment template context
        """
        extra_context = extra_context or {}
        task = ChooseTask.objects.get(id=object_id)
        extra_context['options'] = task.options.all()
        extra_context['answer'] = task.answers.first()

        return super().change_view(
            request, object_id, form_url, extra_context=extra_context,
        )


    def save_model(self, request, obj, form, change):
        options = request._post.getlist("option")
        answers = request._post.getlist("answer")

        if change:
            task: ChooseTask = ChooseTask.objects.get(id=obj.id)
            task.seconds_to_answer = request._post.get("seconds_to_answer")
            task.subject = request._post.get("subject")
            task.number_of_options = request._post.get("number_of_options")
            task.description = request._post.get("description")
        else:
            task = ChooseTask(description=request._post.get("description"),
                    seconds_to_answer=request._post.get("seconds_to_answer"),
                    subject=request._post.get("subject"),
                    number_of_options=request._post.get("number_of_options"),
                    )
        task.save()

        task.options.clear()
        task.answers.clear()

        for option in options:
            option_obj, created = StringOption.objects.get_or_create(option=option.strip())
            task.options.add(option_obj)

        for answer in answers:
            answer_obj, created = StringOption.objects.get_or_create(option=answer.strip())
            task.answers.add(answer_obj)

        # super().save_model(request, obj, form, change)

class CommaTaskAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    search_fields = ['id', "comma_text"]

class BinaryTaskAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    search_fields = ['id', 'additional_text', 'description']

class StringOptionAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    search_fields = ['option']


admin.site.register(StringOption, StringOptionAdmin)
admin.site.register(ChooseTask, ChooseTaskAdmin)
admin.site.register(CommaTask, CommaTaskAdmin)
admin.site.register(BinaryTask, BinaryTaskAdmin)
