FROM python:3.7.13-buster 
WORKDIR /app 

RUN echo "[global]" > /etc/pip.conf
RUN echo "extra-index-url=https://www.piwheels.org/simple" >> /etc/pip.conf

#COPY requirements.txt /app
#RUN pip3 install -r requirements.txt --no-cache-dir

# tensorflow
RUN apt update && apt install libgfortran5 libatlas3-base -y
RUN pip install numpy -i https://www.piwheels.org/simple --no-cache-dir
RUN pip install grpcio -i https://www.piwheels.org/simple --no-cache-dir
RUN pip install tensorflow==1.13.1 --extra-index-url https://www.piwheels.org/simple --no-cache-dir

# scify
RUN pip install kiwisolver -i https://www.piwheels.org/simple --no-cache-dir

RUN pip install matplotlib --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install scipy --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install seaborn --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install statsmodels --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install pandas --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install scikit-learn --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install gitpython --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install requests --extra-index-url https://www.piwheels.org/simple --no-cache-dir
RUN pip install beautifulsoup4 --extra-index-url https://www.piwheels.org/simple --no-cache-dir

#COPY . /app 
ENTRYPOINT ["sh"] 
CMD ["start.sh"]