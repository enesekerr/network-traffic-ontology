import pandas as pd


INPUT_FILE = "../data/flows-20211011.csv"
OUTPUT_FILE = "../data/sampled_flows.csv"



ROWS_PER_SERVICE = 800   # her APP için
MAX_SERVICES = 6         # kaç farklı servis alınacak

CHUNK_SIZE = 200_000     


chunks = pd.read_csv(
    INPUT_FILE,
    chunksize=CHUNK_SIZE,
    low_memory=False
)

selected_services = set()
collected_rows = []

print("Sampling başlıyor")

for chunk in chunks:
    
    chunk = chunk.dropna(subset=["APP", "CATEGORY"])

    for service in chunk["APP"].unique():
        if service not in selected_services:
            
            sample = chunk[chunk["APP"] == service].head(ROWS_PER_SERVICE)
            collected_rows.append(sample)
            selected_services.add(service)

            print(f"Servis eklendi: {service}")

        if len(selected_services) >= MAX_SERVICES:
            break

    if len(selected_services) >= MAX_SERVICES:
        break


# SONUÇ

df_sample = pd.concat(collected_rows, ignore_index=True)

REQUIRED_COLUMNS = [
    "ID",
    "BYTES", "BYTES_REV",
    "PACKETS", "PACKETS_REV",
    "DURATION",
    "APP", "CATEGORY",
    "FLAG_ACK", "FLAG_SYN", "FLAG_FIN",
    "FLAG_RST", "FLAG_PSH", "FLAG_URG",
    "FLAG_ECE", "FLAG_CWR"
]

existing_columns = [c for c in REQUIRED_COLUMNS if c in df_sample.columns]
df_sample = df_sample[existing_columns]


df_sample.to_csv(OUTPUT_FILE, index=False)

print("\n SAMPLING TAMAMLANDI ")
print("Seçilen servis sayısı:", len(selected_services))
print("Toplam satır sayısı:", len(df_sample))
print("Çıktı dosyası:", OUTPUT_FILE)
