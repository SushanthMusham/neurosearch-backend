require('dotenv').config(); 

const express = require('express');
const multer = require('multer');
const axios = require('axios');
const cors = require('cors');
const fs = require('fs');
const FormData = require('form-data');
const path = require('path');

// --- 2. Import Custom Modules ---
const connectDB = require('./src/config/db'); // The DB Connection Logic
const Product = require('./src/models/Product'); // The Data Structure

const app = express();
const PORT = process.env.PORT || 3000;

// --- DOCKER CONFIGURATION ---
// If running in Docker, use the container name "brain_service".
// If running locally, fall back to "127.0.0.1".
const PYTHON_URL = process.env.BRAIN_URL || "http://127.0.0.1:8000";

connectDB(); // Connect to MongoDB Atlas
app.use(cors());
app.use(express.json());
app.use('/uploads', express.static('uploads'));

// writing the rules for multer middleware
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        const dir = './uploads';
        if (!fs.existsSync(dir)) fs.mkdirSync(dir);
        cb(null, dir);
    },
    filename: (req, file, cb) => {
        // Save as "timestamp.jpg" to avoid duplicate names
        cb(null, Date.now() + path.extname(file.originalname));
    }
});

// creating the multer middleware
const upload = multer({ storage: storage }); // passing our rules "storage" to "storage"

// The Upload & Analyze Route 
app.post('/upload', upload.single('image'), async (req, res) => {
    try {
        // Validation
        if (!req.file) return res.status(400).json({ error: "No image uploaded" });
        
        console.log("📸 Image received:", req.file.filename);

        // Send to Python Brain
        const formData = new FormData();
        formData.append('file', fs.createReadStream(req.file.path));

        console.log(`Asking Python Brain at ${PYTHON_URL} to analyze...`);
        
        // UPDATED: Use the dynamic PYTHON_URL variable
        const pythonResponse = await axios.post(`${PYTHON_URL}/vectorize`, formData, {
            headers: { ...formData.getHeaders() }
        });

        const { faiss_id } = pythonResponse.data;
        console.log(`Analyzed! FAISS ID: ${faiss_id}`);

        // Save to MongoDB
        const newProduct = new Product({
            name: req.body.name || "Untitled Product",
            price: req.body.price || 0,
            category: req.body.category || "General",
            imageUrl: `http://localhost:3000/uploads/${req.file.filename}`,
            vectorId: faiss_id 
        });

        await newProduct.save();
        console.log("Saved to MongoDB with ID:", newProduct._id);

        res.json({
            status: "success",
            product: newProduct,
            ai_data: pythonResponse.data
        });

    } catch (error) {
        console.error("Error: ", error.message);
        res.status(500).json({ error: "Processing Failed" });
    }
});

// The Visual Search Route ---
app.post('/search', upload.single('image'), async (req, res) => {
    try {
        if (!req.file) return res.status(400).json({ error: "No query image uploaded" });

        
        const formData = new FormData();
        formData.append('file', fs.createReadStream(req.file.path));

        console.log("Searching for similar items...");
        
        // UPDATED: Use the dynamic PYTHON_URL variable
        const pythonResponse = await axios.post(`${PYTHON_URL}/search`, formData, {
            headers: { ...formData.getHeaders() }
        });

        
        const { similar_ids } = pythonResponse.data;
        console.log("🤖 AI found similar Vector IDs:", similar_ids);

        
        
        const products = await Product.find({
            vectorId: { $in: similar_ids }
        });

        // Return the full products to the user
        res.json({
            status: "success",
            matches: products
        });

    } catch (error) {
        console.error("Search Error:", error.message);
        res.status(500).json({ error: "Search failed" });
    }
});



app.listen(PORT, () => {
    console.log(`🚀 Manager running on http://localhost:${PORT}`);
});