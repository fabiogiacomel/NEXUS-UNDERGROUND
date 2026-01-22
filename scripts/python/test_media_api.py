import requests
import sys
import os

def test_media_integrity():
    base_url = "http://localhost:8000"
    project_root = os.getcwd() # Assuming running from project root
    media_root = os.path.join(project_root, "media", "audio")

    print(f"Testing Media Integirty (API + Filesystem)...")
    print(f"Checking Local Folder: {media_root}")

    # 1. Test Playlist Metadata
    try:
        response = requests.get(f"{base_url}/api/tracks/")
        if response.status_code == 200:
            tracks = response.json()
            print(f"[API SUCCESS] Returned {len(tracks)} database records.")
            
            missing_files = 0
            for t in tracks:
                fname = t['file_path']
                local_file = os.path.join(media_root, fname)
                
                exists = os.path.exists(local_file)
                status = "OK" if exists else "MISSING"
                if not exists: missing_files += 1
                
                print(f" - [{status}] {t['title']} -> {fname}")

            if missing_files > 0:
                print(f"\n[WARNING] {missing_files} files are missing from {media_root}.")
                print("NexusNPC will NOT suggest these tracks until you add the files.")
            else:
                print("\n[PERFECT] All database tracks have physical files.")
                
        else:
            print(f"[FAIL] /api/tracks/ returned {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("[FAIL] Could not connect to backend. Is Docker running?")
        return False
        
    return True

if __name__ == "__main__":
    test_media_integrity()
