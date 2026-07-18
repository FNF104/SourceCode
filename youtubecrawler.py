import pandas as pd
import os # Tambahkan library os untuk berinteraksi dengan sistem file
from googleapiclient.discovery import build

API_KEY = 'MASUKKAN_API_KEY_KAMU_YANG_BARU'

# Misal kamu tidak sengaja memasukkan ID yang sama dua kali
VIDEO_IDS = [
    'CzuMxsImapQ', 
    '', # <-- ID Duplikat (Human Error)
    ''
] 

def get_youtube_comments(api_key, video_id):
    youtube = build('youtube', 'v3', developerKey=api_key)
    comments_data = []
    
    print(f"\nMemulai proses crawling untuk Video ID: {video_id}...")
    
    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100, 
            textFormat="plainText"
        )
        
        while request:
            response = request.execute()
            for item in response['items']:
                comment = item['snippet']['topLevelComment']['snippet']['textDisplay']
                author = item['snippet']['topLevelComment']['snippet']['authorDisplayName']
                published_at = item['snippet']['topLevelComment']['snippet']['publishedAt']
                
                comments_data.append({
                    'Video_ID': video_id, 
                    'Tanggal': published_at,
                    'Username': author,
                    'Komentar': comment
                })
            
            if 'nextPageToken' in response:
                request = youtube.commentThreads().list_next(
                    previous_request=request, previous_response=response
                )
            else:
                break
                
    except Exception as e:
        print(f"[-] Terjadi kesalahan pada video {video_id}: {e}")
        
    return comments_data

# --- BAGIAN YANG DIMODIFIKASI ---
for vid in VIDEO_IDS:
    file_name = f'raw_mbg_{vid}.csv'
    
    # MITIGASI HUMAN ERROR: Cek apakah file sudah pernah di-crawl sebelumnya
    if os.path.exists(file_name):
        print(f"\n[SKIP] Video {vid} diabaikan. File '{file_name}' sudah ada di folder!")
        continue # Langsung lompat ke ID video berikutnya, menghemat kuota API
    
    # Jika file belum ada, barulah script memanggil fungsi crawling ke YouTube
    data = get_youtube_comments(API_KEY, vid)
    
    if data: 
        df = pd.DataFrame(data)
        df.to_csv(file_name, index=False, encoding='utf-8')
        print(f"[+] Berhasil menyimpan {len(df)} komentar ke file '{file_name}'.")
    else:
        print(f"[-] Tidak ada data komentar yang ditarik dari video {vid}.")

print("\n--- Seluruh Proses Crawling Selesai! ---")