from django.db import models

class Document(models.Model):
    file = models.FileField(upload_to='documents/')
    doc_type = models.CharField(max_length=100, blank=True)
    summary = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Document {self.id} - {self.doc_type}"
