from uvicorn import run as uvicorn_run

if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from runners_sin_edad.main import app
    uvicorn_run(app, host="0.0.0.0", port=8000, reload=True)
