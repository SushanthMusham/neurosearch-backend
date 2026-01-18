import requests
import time
import os

# CONFIGURATION
BASE_URL = "http://localhost:3000"
TEST_IMAGE = "test_image.jpeg"  # Make sure this file exists!
PRODUCT_NAME = "Test_Flagship_Phone"
PRICE = "99999"

def log(msg, status="INFO"):
    colors = {"INFO": "\033[94m", "SUCCESS": "\033[92m", "FAIL": "\033[91m", "END": "\033[0m"}
    print(f"{colors.get(status, '')}[{status}] {msg}{colors['END']}")

def test_health():
    """Simple check to see if the server is up."""
    try:
        # We don't have a specific health route, but we can check if the server accepts connection
        requests.get(BASE_URL)
        log("Manager Service is reachable", "SUCCESS")
        return True
    except requests.exceptions.ConnectionError:
        log("Manager Service is DOWN. Start it with 'node server.js'", "FAIL")
        return False

def test_upload_flow():
    """1. Uploads a product and measures time."""
    log(f"🚀 Starting Upload Test for {PRODUCT_NAME}...")
    
    if not os.path.exists(TEST_IMAGE):
        log(f"File '{TEST_IMAGE}' not found. Please put a dummy image in this folder.", "FAIL")
        return None

    start_time = time.time()
    
    with open(TEST_IMAGE, 'rb') as img:
        files = {'image': img}
        data = {'name': PRODUCT_NAME, 'price': PRICE}
        
        try:
            response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                json_data = response.json()
                product_id = json_data['product']['_id']
                vector_id = json_data['product']['vectorId']
                
                log(f"Upload Successful in {duration:.2f}s", "SUCCESS")
                log(f"  > MongoDB ID: {product_id}")
                log(f"  > Vector ID: {vector_id}")
                return product_id
            else:
                log(f"Upload Failed: {response.text}", "FAIL")
                return None
                
        except Exception as e:
            log(f"Exception during upload: {str(e)}", "FAIL")
            return None

def test_search_flow(target_id):
    """2. Searches for the same image and checks if the uploaded ID appears."""
    log("🔍 Starting Search Accuracy Test...")
    
    start_time = time.time()
    
    with open(TEST_IMAGE, 'rb') as img:
        files = {'image': img}
        
        try:
            response = requests.post(f"{BASE_URL}/search", files=files)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                results = response.json().get('matches', [])
                
                # CHECK: Is our uploaded product in the results?
                found = False
                for item in results:
                    if item['_id'] == target_id:
                        found = True
                        break
                
                if found:
                    log(f"Search Successful in {duration:.2f}s", "SUCCESS")
                    log(f"✅ The AI correctly identified '{PRODUCT_NAME}'!", "SUCCESS")
                else:
                    log("❌ The AI found items, but NOT the one we just uploaded.", "FAIL")
                    log(f"   Top result: {results[0]['name'] if results else 'None'}")
                    
            else:
                log(f"Search Request Failed: {response.text}", "FAIL")
                
        except Exception as e:
            log(f"Exception during search: {str(e)}", "FAIL")

if __name__ == "__main__":
    print("========================================")
    print("      NEUROSEARCH BACKEND AUDIT         ")
    print("========================================")
    
    if test_health():
        # 1. Upload
        p_id = test_upload_flow()
        
        # 2. Search (Only if upload worked)
        if p_id:
            # Sleep briefly to ensure DB consistency (optional but good for real-world tests)
            time.sleep(1) 
            test_search_flow(p_id)
            
    print("\n========================================")