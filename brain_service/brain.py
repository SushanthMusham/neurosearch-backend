from fastapi import FastAPI, UploadFile, File
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch
import faiss
import io


print("Loading Model...")
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

# Create the Memory (FAISS) - CLIP uses 512 numbers per image
index = faiss.IndexFlatL2(512)

app = FastAPI()

@app.post("/vectorize")
async def vectorize_image(file: UploadFile = File(...)):
    # Step 1: Read the uploaded image
    image_data = await file.read()
    image = Image.open(io.BytesIO(image_data))

    # Step 2: Ask CLIP to convert Image -> Numbers
    inputs = processor(images=image, return_tensors="pt")
    with torch.no_grad():
        vector = model.get_image_features(**inputs).numpy()

    # Step 3: Save to Memory
    faiss.normalize_L2(vector)
    index.add(vector)

    return {
        "vector": vector.tolist(),
        "faiss_id": index.ntotal - 1  # The ID is just the current count
    }

@app.post("/search")
async def search(file: UploadFile = File(...)):
    # Step 1: Read the image we want to find
    image_data = await file.read()
    image = Image.open(io.BytesIO(image_data))

    # Step 2: Convert Image -> Numbers
    inputs = processor(images=image, return_tensors="pt")
    with torch.no_grad():
        vector = model.get_image_features(**inputs).numpy()

    # Step 3: Search FAISS for the closest match
    faiss.normalize_L2(vector)
    distances, indices = index.search(vector, k=1) # Find top 1 match

    # Get the ID of the result
    best_match_id = int(indices[0][0])

    return {
        "similar_ids": [best_match_id]
    }