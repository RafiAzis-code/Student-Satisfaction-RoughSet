import pandas as pd
import matplotlib.pyplot as plt
from tabulate import tabulate
import os

# =========================================================================
# 1. PERSIAPAN DATA (PREPROCESSING)
# =========================================================================
file_path = 'data.xlsx'

def load_data(path):
    try:
        # Mencoba membaca dengan engine python untuk kestabilan parser [cite: 1]
        data = pd.read_csv(path, sep=',', engine='python', on_bad_lines='skip', encoding='latin1')
        return data.dropna(subset=[data.columns[4]])
    except:
        # Fallback ke Excel jika file biner [cite: 1]
        data = pd.read_excel(path.replace(' - Form Responses 1.csv', ''))
        return data.dropna(subset=[data.columns[4]])

df = load_data(file_path)

# Identifikasi Atribut Kondisi (C) dan Atribut Keputusan (D) 
attributes = df.columns[4:14].tolist()
# Membuat target keputusan berdasarkan rata-rata skor kuesioner
df['Decision'] = df[attributes].mean(axis=1).apply(lambda x: 'Puas' if x >= 3.5 else 'Tidak Puas')

def get_consistency(data, attrs, target):
    """Menghitung Gamma (Consistency) Model Pawlak """
    if not attrs: return 0.0
    grouped = data.groupby(attrs)[target].nunique()
    consistent_groups = grouped[grouped == 1].index
    pos_region_size = data[data.set_index(attrs).index.isin(consistent_groups)].shape[0]
    return pos_region_size / len(data)

# =========================================================================
# PERHITUNGAN ANALISIS (CORE LOGIC)
# =========================================================================

# --- Nomor 1: Konsistensi ---
gamma_total = get_consistency(df, attributes, 'Decision')

# --- Nomor 2: Signifikansi ---
sig_results = []
for attr in attributes:
    reduced = [a for a in attributes if a != attr]
    sig = gamma_total - get_consistency(df, reduced, 'Decision')
    sig_results.append([attr, round(sig, 4)])
df_sig = pd.DataFrame(sig_results, columns=['Atribut', 'Signifikansi'])

# --- Nomor 3: Reduction & Looping ---
# a) Urutan Ascending 
df_sig_sorted = df_sig.sort_values(by='Signifikansi', ascending=True)

current_reduct = attributes.copy()
loop_log = []

# b) Proses Looping 
for idx, row in df_sig_sorted.iterrows():
    attr_test = row['Atribut']
    temp_list = [a for a in current_reduct if a != attr_test]
    
    if not temp_list: continue # Menghindari himpunan kosong
    
    new_gamma = get_consistency(df, temp_list, 'Decision')
    
    # c) Jika konsistensi tidak berubah, hapus permanen 
    status = "TETAP (Penting)"
    if round(new_gamma, 4) >= round(gamma_total, 4):
        current_reduct.remove(attr_test)
        status = "HAPUS (Redundan)"
    
    loop_log.append([attr_test[:45]+"...", "a. Uji Hapus", f"b. {round(new_gamma, 4)}", f"c. {status}"])

# --- Nomor 4: Ketidakkonsistenan ---
groups_check = df.groupby(attributes)['Decision'].nunique()
inconsistent_idx = groups_check[groups_check > 1].index

# =========================================================================
# JAWABAN SOAL UAS
# =========================================================================
report = []
report.append("="*95)
report.append(" DAFTAR SOAL UAS (KELOMPOK) - MODEL ROUGH SET PAWLAK ")
report.append("="*95)
report.append("1. Hitunglah konsistensi data! Jelaskan maksud dari konsistensi data tersebut!")
report.append("2. Hitunglah signifikansi untuk masing-masing atribut!")
report.append("3. a)Urutkan atribut berdasarkan signifikansinya secara ascending")
report.append("   b)Dengan menggunakan looping poin berdasarkan poin (a)")
report.append("     a) Coba hapus atribut")
report.append("     b) Hitung konsistensi")
report.append("     c) Jika konsistensi tidak berubah,maka hapus permanen")
report.append("   c)Apakah atribut yang tersisa")
report.append("4. Tampilkan data yang tidak konsisten!")
report.append("\n" + "*"*95 + "\n")

report.append("="*95)
report.append(" JAWABAN SOAL UAS (KELOMPOK) - MODEL ROUGH SET PAWLAK ")
report.append("="*95)

# --- JAWABAN 1 ---
report.append(f"\n[JAWABAN NOMOR 1]")
report.append(f"Nilai Konsistensi Data (Gamma): {gamma_total:.4f}")
report.append("Maksud Konsistensi: Rasio antara jumlah objek dalam wilayah positif (data yang tidak konflik)")
report.append("terhadap total seluruh objek. Nilai 1.0 berarti seluruh atribut kondisi mampu menentukan")
report.append("keputusan secara pasti tanpa adanya ambiguitas klasifikasi.")

# --- JAWABAN 2 ---
report.append(f"\n[JAWABAN NOMOR 2]")
report.append("Tabel Signifikansi Atribut:")
report.append(tabulate(df_sig, headers=['Atribut Kondisi', 'Nilai Signifikansi'], tablefmt='fancy_grid'))

# --- JAWABAN 3 ---
report.append(f"\n[JAWABAN NOMOR 3]")
report.append("a) Urutan Atribut Berdasarkan Signifikansi (Ascending):")
report.append(tabulate(df_sig_sorted, headers='keys', tablefmt='grid', showindex=False))

report.append("\nb) Proses Looping Berdasarkan Poin (a):")
report.append(tabulate(loop_log, headers=["Atribut", "a.Hapus Atribut", "b.Hitung Konsistentsi", "c.Hapus Permanen"], tablefmt="grid"))

report.append("\nc) Atribut yang Tersisa (Reduct Akhir):")
for i, a in enumerate(current_reduct, 1):
    report.append(f"    {i}. {a}")

# --- JAWABAN 4 ---
report.append(f"\n[JAWABAN NOMOR 4]")
if inconsistent_idx.empty:
    report.append("Hasil: Berdasarkan program, tidak ditemukan data yang tidak konsisten.")
else:
    inconsistent_data = df[df.set_index(attributes).index.isin(inconsistent_idx)]
    report.append(tabulate(inconsistent_data[['Nama Lengkap', 'Decision'] + attributes[:2]].head(), headers='keys', tablefmt='psql'))

# --- FINALISASI ---
final_output = "\n".join(report)
print(final_output)

# Ekspor Laporan
with open('Jawaban_UAS_model_pawlak.txt', 'w', encoding='utf-8') as f:
    f.write(final_output)

# Visualisasi
plt.figure(figsize=(12, 8))
plt.barh([a[:40] for a in df_sig_sorted['Atribut']], df_sig_sorted['Signifikansi'], color='orange')
plt.xlabel('Nilai Signifikansi')
plt.title('Grafik Signifikansi Atribut - Model Pawlak')
plt.tight_layout()
plt.savefig('visualisasi_signifikansi_model_pawlak.png')

print(f"\n✅ Laporan 'Jawaban_UAS_model_pawlak.txt' dan grafik visualisasi berhasil dibuat.")