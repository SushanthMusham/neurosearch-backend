const mongoose = require('mongoose');

// The structure of "Product" in the database
const productSchema = new mongoose.Schema({
  name: { type: String, required: true },      // e.g., "Red Nike Shoe"
  price: { type: Number, required: true },     // e.g., 4999
  category: { type: String, default: "General" }, 
  imageUrl: { type: String, required: true },  // This is to show the image on React later
  vectorId: { type: Number, required: true },  // This ID matches the Python FAISS ID
  createdAt: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Product', productSchema);