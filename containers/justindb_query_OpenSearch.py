#!/usr/bin/env python3
# Reference: https://github.com/DUNE/dune-justin/blob/main/database/justin-check-db 
import os
import sys
import ssl
import pwd
import stat
import json
import time
import base64
import socket
import subprocess
import urllib.request
import pathlib
import xml.dom.minidom

import pymysql
pymysql.install_as_MySQLdb()
MySQLdb=pymysql

import justin

class justinError(Exception):
  pass

def logLine(text):
  sys.stdout.write(time.strftime('%b %d %H:%M:%S [') + str(os.getpid()) + ']: ' + text + '\n')
  sys.stdout.flush()


justin.readConf()

try:
  justin.conn = MySQLdb.connect(
                         host   = socket.gethostbyname(justin.mysqlHostname),
                         user   = justin.mysqlUsername,
                         passwd = justin.mysqlPassword,
                         db     = justin.mysqlDbName)
  justin.conn.autocommit(False)
  justin.cur = justin.conn.cursor(MySQLdb.cursors.DictCursor)
except Exception as e:
  logLine('Failed to create database connection (' + str(e) + ')')
  sys.exit(1)

#for eventTypeID in justin.eventTypes:
for eventTypeID in ("x"):
    #query = ("SELECT principal_name AS user, site_name AS site, job_state AS state, COUNT(justin_job_id) AS count, COUNT(*) AS _doc_count FROM jobs LEFT JOIN sites ON jobs.site_id=sites.site_id LEFT JOIN workflows ON jobs.workflow_id=workflows.workflow_id LEFT JOIN users ON workflows.user_id=users.user_id LEFT JOIN principal_names ON users.main_pn_id=principal_names.pn_id WHERE finished_time = '1970-01-01 00:00:00' OR finished_time > '2026-06-26 00:00:00' GROUP BY principal_name, site_name, job_state")
   
# Ref. https://stackoverflow.com/questions/29409679/mysql-curdate-1 
# Ref. https://www.w3schools.com/SQl/func_mysql_subdate.asp
 
    query = ("SELECT principal_name AS user, site_name AS site, job_state AS state, COUNT(justin_job_id) AS count, COUNT(*) AS _doc_count FROM jobs LEFT JOIN sites ON jobs.site_id=sites.site_id LEFT JOIN workflows ON jobs.workflow_id=workflows.workflow_id LEFT JOIN users ON workflows.user_id=users.user_id LEFT JOIN principal_names ON users.main_pn_id=principal_names.pn_id WHERE finished_time = '1970-01-01 00:00:00' OR finished_time >= CURDATE() - INTERVAL 1 DAY GROUP BY principal_name, site_name, job_state")

    #query = ('SELECT * FROM jobs')
    #print(query)
    try:
        #result = justin.select('SELECT * FROM jobs;',True,10,True)
        result = justin.select(query)
        for i in range (len(result)):
             print(json.dumps(result[i]))
    except Exception as e:
        logLine('Failed to update %d,%s,%s (%s)'
            % (eventTypeID,
               justin.eventTypes[eventTypeID][0],
               justin.eventTypes[eventTypeID][1],
               str(e)))

#print (result)
justin.conn.close()
sys.exit(0)



