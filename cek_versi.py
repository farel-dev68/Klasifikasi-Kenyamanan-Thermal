import importlib
import sys


REQUIRED_LIBRARIES = [
    ("pandas", "pandas"),
    ("scikit-learn", "sklearn"),
    ("joblib", "joblib"),
    ("pyserial", "serial"),
    ("streamlit", "streamlit"),
]


def main() -> None:
    print("=" * 48)
    print("       CEK VERSI PYTHON & LIBRARY PROYEK")
    print("=" * 48)
    print(f"{'Python':<18} : {sys.version.split()[0]}")
    print("-" * 48)

    all_ok = True
    for display_name, module_name in REQUIRED_LIBRARIES:
        try:
            module = importlib.import_module(module_name)
            version = getattr(module, "__version__", "Terinstall (tanpa __version__)")
            status = "OK"
            if display_name == "scikit-learn" and version != "1.6.1":
                status = "PERINGATAN (disarankan 1.6.1)"
            print(f"{display_name:<18} : {version:<15} [{status}]")
        except ImportError:
            all_ok = False
            print(f"{display_name:<18} : {'BELUM TERINSTALL':<15} [ERROR]")

    print("=" * 48)
    if all_ok:
        print("Status: Semua library utama sudah terinstall.")
    else:
        print("Status: Ada library yang belum terinstall.")


if __name__ == "__main__":
    main()
