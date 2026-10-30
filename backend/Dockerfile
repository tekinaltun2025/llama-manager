FROM python:3.11-slim

WORKDIR /app

# Sistem bağımlılıkları
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    && rm -rf /var/lib/apt/lists/*

# Llama-cpp-python için environment variable
ENV CMAKE_ARGS="-DLLAMA_CUBLAS=on"
ENV FORCE_CMAKE=1

# Önce sadece llama-cpp-python'u kurmayı dene
RUN pip install llama-cpp-python --no-cache-dir

# Geri kalan bağımlılıklar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodunu kopyala
COPY . .

# Veri dizinini oluştur
RUN mkdir -p /app/data/presets

# Llama-server'ın PATH'de olduğundan emin ol (genellikle /usr/local/bin'e kurulur)

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
