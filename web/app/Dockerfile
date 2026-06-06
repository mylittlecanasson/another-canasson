FROM python:3.7.16-buster
WORKDIR /app 

RUN echo "[global]" > /etc/pip.conf
RUN echo "extra-index-url=https://www.piwheels.org/simple" >> /etc/pip.conf

COPY requirements.txt /app
RUN pip3 install -r requirements.txt --no-cache-dir
RUN apt update -y
RUN apt install libatlas-base-dev openssh-client -y

COPY . /app 

# Create non-root user for better security
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

ENTRYPOINT ["sh"] 
CMD ["start.sh"]
