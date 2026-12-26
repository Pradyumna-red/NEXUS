FROM python:3.11-slim
WORKDIR /srv
COPY backend ./backend
COPY mcp_server/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
ENV PYTHONPATH=/srv
EXPOSE 8001
CMD ["python", "mcp_server/server.py"]