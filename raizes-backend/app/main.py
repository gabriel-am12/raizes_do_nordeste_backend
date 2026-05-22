from fastapi import FastAPI

app = FastAPI(
    title="API Raízes do Nordeste",
    description="Backend para gestão de pedidos, estoques e pagamentos mock.",
    version="1.0.0",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}