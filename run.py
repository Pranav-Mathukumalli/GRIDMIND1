"""
GridMind — One-click launcher
python run.py              → starts API + dashboard
python run.py --api-only   → API only
python run.py --dash-only  → dashboard only
python run.py --voice      → voice assistant
"""
import subprocess, sys, os, time, argparse

BASE = os.path.dirname(os.path.abspath(__file__))

def start_api():
    print("[GridMind] API → http://localhost:8000  |  Docs → http://localhost:8000/docs")
    subprocess.Popen(
        [sys.executable,"-m","uvicorn","api.main:app","--reload","--port","8000"],
        cwd=BASE
    )

def start_dashboard():
    print("[GridMind] Dashboard → http://localhost:8501")
    subprocess.Popen(
        [sys.executable,"-m","streamlit","run","dashboard/app.py",
         "--server.port","8501",
         "--theme.base","dark",
         "--theme.primaryColor","#00d4ff",
         "--theme.backgroundColor","#0a0e1a",
         "--theme.secondaryBackgroundColor","#111827",
         "--theme.textColor","#e2e8f0"],
        cwd=BASE
    )

def start_voice(lang="en"):
    subprocess.run([sys.executable,"voice/assistant.py","--lang",lang], cwd=BASE)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--api-only",  action="store_true")
    p.add_argument("--dash-only", action="store_true")
    p.add_argument("--voice",     action="store_true")
    p.add_argument("--lang",      default="en", choices=["en","kn","hi"])
    args = p.parse_args()

    print("""
  ╔══════════════════════════════════════════╗
  ║  ⚡ GridMind — BESCOM Smart Intelligence ║
  ║     Team Vision Elite                    ║
  ╚══════════════════════════════════════════╝""")

    if args.voice:
        start_voice(args.lang); return
    if args.api_only:
        start_api()
    elif args.dash_only:
        start_dashboard()
    else:
        start_api(); time.sleep(2); start_dashboard()

    print("\n  Dashboard → http://localhost:8501")
    print("  API       → http://localhost:8000")
    print("  API Docs  → http://localhost:8000/docs")
    print("  Ctrl+C to stop\n")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        print("\n[GridMind] Shutdown. Goodbye!")

if __name__ == "__main__":
    main()