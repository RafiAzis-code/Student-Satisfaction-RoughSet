import pandas as pd
import matplotlib.pyplot as plt
from tabulate import tabulate
import os

# =========================================================================
# 1. PERSIAPAN DATA (PREPROCESSING)
# =========================================================================
# Nama file sesuai dengan dataset yang digunakan
file_path = 'data.xlsx'

def load_data(path):
    try:
        # Mencoba membaca Excel
        data = pd.read_excel(path)
        return data.dropna(subset=[data.columns[4]])
    except:
        try:
            # Fallback ke CSV jika file Excel tidak terbaca langsung
            csv_path = path + ' - Form Responses 1.csv'
            data = pd.read_csv(csv_path, sep=',', engine='python', on_bad_lines='skip', encoding='latin1')
            return data.dropna(subset=[data.columns[4]])
        except Exception as e:
            print(f"❌ Gagal memuat file: {e}")
            exit()

df = load_data(file_path)

# Identifikasi Atribut Kondisi (C) dan Atribut Keputusan (D)
attributes = df.columns[4:14].tolist()
# Membuat target keputusan (Puas jika rata-rata skor >= 3.5)
df['Decision'] = df[attributes].mean(axis=1).apply(lambda x: 'Puas' if x >= 3.5 else 'Tidak Puas')

# Nilai Beta sesuai instruksi UAS
BETA = 0.7 

def get_vprs_consistency(data, attrs, target, beta):
    """Menghitung Konsistensi Model Variable Precision Rough Set (VPRS)"""
    if not attrs: return 0.0
    groups = data.groupby(attrs)[target]
    positive_region_size = 0
    for _, group in groups:
        # Menghitung proporsi mayoritas dalam grup
        prop = group.value_counts(normalize=True).max()
        # VPRS Rule: Jika proporsi mayoritas >= beta, maka masuk wilayah positif
        if prop >= beta:
            positive_region_size += len(group)
    return positive_region_size / len(data)

# =========================================================================
# 2. PERHITUNGAN ANALISIS (CORE LOGIC)
# =========================================================================

# --- Nomor 5: Konsistensi VPRS ---
gamma_vprs_total = get_vprs_consistency(df, attributes, 'Decision', BETA)

# --- Nomor 6: Signifikansi VPRS ---
sig_vprs_results = []
for attr in attributes:
    reduced = [a for a in attributes if a != attr]
    sig = gamma_vprs_total - get_vprs_consistency(df, reduced, 'Decision', BETA)
    sig_vprs_results.append([attr, round(sig, 4)])
df_sig_vprs = pd.DataFrame(sig_vprs_results, columns=['Atribut', 'Signifikansi'])

# --- Nomor 7: Seleksi Atribut (Descending) ---
# a) Urutan Descending
df_sig_vprs_sorted = df_sig_vprs.sort_values(by='Signifikansi', ascending=False)

# b) Inisialisasi seleksi_atribut
seleksi_atribut = []
loop_vprs_log = []

# c) Looping berdasarkan urutan descending
for idx, row in df_sig_vprs_sorted.iterrows():
    attr_name = row['Atribut']
    
    # a. Tambahkan atribut ke seleksi_atribut
    seleksi_atribut.append(attr_name)
    
    # b. Hitung konsistensi pada variabel seleksi_atribut
    current_gamma = get_vprs_consistency(df, seleksi_atribut, 'Decision', BETA)
    
    # c. Jika konsistensi sudah sama dengan konsistensi total, maka STOP
    status = "Lanjut"
    stop_signal = False
    if round(current_gamma, 4) >= round(gamma_vprs_total, 4):
        status = "STOP (Konsistensi Tercapai)"
        stop_signal = True
    
    loop_vprs_log.append([len(seleksi_atribut), attr_name[:45]+"...", round(current_gamma, 4), status])
    if stop_signal: break

# --- Nomor 8: Ketidakkonsistenan VPRS ---
# Dalam VPRS, data tidak konsisten adalah grup yang proporsi mayoritasnya < BETA
groups_check = df.groupby(attributes)['Decision']
inconsistent_list = []
for name, group in groups_check:
    max_prop = group.value_counts(normalize=True).max()
    if max_prop < BETA:
        inconsistent_list.append([str(name)[:50], group.value_counts().to_dict(), round(max_prop, 2)])

# =========================================================================
# 3. JAWABAN SOAL UAS
# =========================================================================
report = []
report.append("="*95)
report.append(" DAFTAR SOAL UAS (KELOMPOK) - MODEL VARIABLE PRECISION ROUGH SET (VPRS) ")
report.append("="*95)
report.append("5. Hitunglah konsistensi data! Jelaskan maksud dari konsistensi data tersebut!")
report.append("6. Hitunglah signifikansi untuk masing-masing atribut!")
report.append("7. a) Urutkan atribut berdasarkan signifikansinya secara descending")
report.append("   b) Inisialisasi seleksi_atribut = []")
report.append("   c) Dengan menggunakan looping poin berdasarkan poin (a)")
report.append("      a) Tambahkan atribut pada looping ke seleksi_atribut")
report.append("      b) Hitung konsistensi data dengan atribut pada variable seleksi_atribut")
report.append("      c) jika konsistensi sudah sama dengan konsistensi total,maka STOP")
report.append("   d) Apakah atribut yang terdapat pada seleksi_atribut")
report.append("8. Dengan menggunakan program, tampilkan data yang tidak konsisten!")
report.append("\n" + "*"*95 + "\n")

report.append("="*95)
report.append(" JAWABAN SOAL UAS (KELOMPOK) - MODEL VARIABLE PRECISION ROUGH SET (VPRS) ")
report.append("="*95)

# --- JAWABAN 5 ---
report.append(f"\n[JAWABAN NOMOR 5]")
report.append(f"Hasil Perhitungan: Nilai Konsistensi Data (Gamma VPRS) = {gamma_vprs_total:.4f}")
report.append(f"\nMaksud Konsistensi (Beta={BETA}): Menunjukkan proporsi data yang masuk ke wilayah positif")
report.append(f"dengan ambang batas toleransi ketidakkonsistenan sebesar {round((1-BETA)*100)}%. Nilai ini")
report.append("menunjukkan seberapa kuat atribut kuesioner menentukan tingkat kepuasan mahasiswa.")

# --- JAWABAN 6 ---
report.append(f"\n[JAWABAN NOMOR 6]")
report.append("Tabel Signifikansi Atribut (Model VPRS):")
report.append(tabulate(df_sig_vprs, headers=['Atribut Kondisi', 'Nilai Signifikansi'], tablefmt='fancy_grid'))

# --- JAWABAN 7 ---
report.append(f"\n[JAWABAN NOMOR 7]")
report.append("a) Urutan Atribut Berdasarkan Signifikansi (Descending):")
report.append(tabulate(df_sig_vprs_sorted, headers='keys', tablefmt='grid', showindex=False))

report.append("\nc) Proses Looping Seleksi Atribut:")
report.append(tabulate(loop_vprs_log, headers=["Step", "a.Atribut Ditambahkan", "b.Konsistensi", "c.Status"], tablefmt="grid"))

report.append("\nd) Atribut yang Terpilih pada 'seleksi_atribut' (Reduct Akhir):")
for i, a in enumerate(seleksi_atribut, 1):
    report.append(f"    {i}. {a}")

# --- JAWABAN 8 ---
report.append(f"\n[JAWABAN NOMOR 8]")
if not inconsistent_list:
    report.append(f"Hasil: Tidak ditemukan data yang tidak konsisten pada tingkat kepercayaan Beta = {BETA}.")
else:
    report.append(f"Ditemukan {len(inconsistent_list)} kelompok data tidak konsisten (Proporsi < {BETA}):")
    report.append(tabulate(inconsistent_list, headers=["Pola Atribut", "Distribusi Keputusan", "Proporsi"], tablefmt='grid'))

# --- FINALISASI ---
final_output = "\n".join(report)
print(final_output)

# Ekspor Laporan ke File Teks
with open('Jawaban_UAS_model_variable_precision_rough_set.txt', 'w', encoding='utf-8') as f:
    f.write(final_output)

# Visualisasi Grafik Signifikansi
plt.figure(figsize=(12, 8))
plt.barh([a[:40] for a in df_sig_vprs_sorted['Atribut'][::-1]], df_sig_vprs_sorted['Signifikansi'][::-1], color='skyblue')
plt.xlabel('Nilai Signifikansi')
plt.title(f'Grafik Signifikansi Atribut - Model Variable Precision Rough Set')
plt.tight_layout()
plt.savefig('visualisasi_signifikansi_variable_precision_rough_set.png')

print(f"\n✅ Laporan 'Jawaban_UAS_model_variable_precision_rough_set.txt' dan grafik visualisasi berhasil dibuat.")