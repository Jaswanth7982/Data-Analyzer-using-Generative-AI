import os
from mistralai import Mistral
from django.shortcuts import render, redirect, get_object_or_404
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from PyPDF2 import PdfReader
from .models import Document

# Configure Mistral
client = Mistral(api_key=os.getenv('MISTRAL_API_KEY', 'Um1CSbCiwx5lOyI2aMav9D3FlGxQkAlv'))

def extract_text_from_file(file_path):
    if file_path.endswith('.pdf'):
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    else:
        # For other files, assume text
        with open(file_path, 'r') as f:
            return f.read()

def analyze_document(text):
    prompt = f"Analyze this document and provide:\n1. Document type\n2. Summary and key insights\n\nDocument content:\n{text[:5000]}"  # Limit text
    response = client.chat.complete(
        model="mistral-large-latest",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def home(request):
    return redirect('upload')

def upload(request):
    if request.method == 'POST':
        file = request.FILES.get('file')
        if file:
            # Save file
            file_name = default_storage.save(f'documents/{file.name}', ContentFile(file.read()))
            file_path = default_storage.path(file_name)

            # Extract text
            text = extract_text_from_file(file_path)

            # Analyze with Gemini
            analysis = analyze_document(text)

            # Parse analysis (simple split)
            lines = analysis.split('\n')
            doc_type = lines[0] if lines else 'Unknown'
            summary = '\n'.join(lines[1:])

            # Save to DB
            doc = Document.objects.create(
                file=file_name,
                doc_type=doc_type,
                summary=summary
            )

            return redirect('analysis', doc_id=doc.id)
    return render(request, 'analyzer/upload.html')

def analysis(request, doc_id):
    doc = get_object_or_404(Document, id=doc_id)
    return render(request, 'analyzer/analysis.html', {'doc': doc})

def chat(request, doc_id):
    doc = get_object_or_404(Document, id=doc_id)
    answer = None
    if request.method == 'POST':
        question = request.POST.get('question')
        # Load document text
        file_path = default_storage.path(doc.file.path)
        text = extract_text_from_file(file_path)

        # Ask Mistral
        prompt = f"Based on this document, answer the question: {question}\n\nDocument:\n{text[:5000]}"
        response = client.chat.complete(
            model="mistral-large-latest",
            messages=[{"role": "user", "content": prompt}]
        )
        answer = response.choices[0].message.content
    return render(request, 'analyzer/chat.html', {'answer': answer})
