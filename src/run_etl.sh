#!/bin/bash

############################################
# Azure ETL Demo
############################################

RUN_DATE=$1

if [ -z "$RUN_DATE" ]; then
    echo "Usage: ./run_etl.sh YYYY-MM-DD"
    exit 1
fi

LOG_DIR=logs
mkdir -p ${LOG_DIR}

LOG_FILE=${LOG_DIR}/etl_${RUN_DATE}.log

echo "==========================================" | tee -a ${LOG_FILE}
echo "ETL Started : $(date)" | tee -a ${LOG_FILE}
echo "Run Date    : ${RUN_DATE}" | tee -a ${LOG_FILE}
echo "==========================================" | tee -a ${LOG_FILE}

echo "Activating Python Virtual Environment..." | tee -a ${LOG_FILE}
source /home/azureuser/project-etl/src/venv/bin/activate
workdir=/home/azureuser/project-etl/src
#####################################################
# Extract
#####################################################

echo "" | tee -a ${LOG_FILE}
echo "Starting Extract..." | tee -a ${LOG_FILE}

python $workdir/extract.py

if [ $? -ne 0 ]; then
    echo "Extract Failed" | tee -a ${LOG_FILE}
    exit 1
fi

echo "Extract Completed Successfully" | tee -a ${LOG_FILE}

#####################################################
# Transform
#####################################################

echo "" | tee -a ${LOG_FILE}
echo "Starting Transform..." | tee -a ${LOG_FILE}

python $workdir/transform.py

if [ $? -ne 0 ]; then
    echo "Transform Failed" | tee -a ${LOG_FILE}
    exit 1
fi

echo "Transform Completed Successfully" | tee -a ${LOG_FILE}

#####################################################
# Load CSV / Output
#####################################################

echo "" | tee -a ${LOG_FILE}
echo "Starting File Load..." | tee -a ${LOG_FILE}

python $workdir/load.py

if [ $? -ne 0 ]; then
    echo "File Load Failed" | tee -a ${LOG_FILE}
    exit 1
fi

echo "File Load Completed Successfully" | tee -a ${LOG_FILE}

#####################################################
# Load to Azure PostgreSQL
#####################################################

echo "" | tee -a ${LOG_FILE}
echo "Starting Database Load..." | tee -a ${LOG_FILE}

python load.py

if [ $? -ne 0 ]; then
    echo "Database Load Failed" | tee -a ${LOG_FILE}
    exit 1
fi

echo "Database Load Completed Successfully" | tee -a ${LOG_FILE}

echo ""
echo "==========================================" | tee -a ${LOG_FILE}
echo "ETL Finished : $(date)" | tee -a ${LOG_FILE}
echo "Status       : SUCCESS" | tee -a ${LOG_FILE}
echo "==========================================" | tee -a ${LOG_FILE}

deactivate

