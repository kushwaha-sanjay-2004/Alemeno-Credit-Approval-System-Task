FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project
COPY ./backend /app/backend
COPY entrypoint.sh /app/entrypoint.sh
COPY customer_data.xlsx /app/customer_data.xlsx
COPY loan_data.xlsx /app/loan_data.xlsx

RUN chmod +x /app/entrypoint.sh

WORKDIR /app/backend

EXPOSE 8000

CMD ["/app/entrypoint.sh"]
