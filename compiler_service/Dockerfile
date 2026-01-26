FROM python:3.11-alpine

# Install GCC and build tools (build-base includes gcc, make, libc-dev)
RUN apk add --no-cache build-base

# Install Flask
RUN pip install flask

WORKDIR /app
COPY server.py .

EXPOSE 5000

CMD ["python", "server.py"]
