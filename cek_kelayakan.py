import joblib
import sklearn

paket = joblib.load("model_rf_kenyamanan_termal.joblib")

print("sklearn di Colab (saat training):", paket["versi_sklearn"])
print("sklearn di laptop (sekarang)    :", sklearn.__version__)
print("Parameter model                 :", paket["parameter"])
print("Metrik uji                      :", paket["metrik_uji"])
print("Kategori country                :", paket["kategori"]["country"])
print("Kategori cooling_strategy       :", paket["kategori"]["cooling_strategy"])