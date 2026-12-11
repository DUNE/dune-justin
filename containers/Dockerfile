# Dockerfile for justIN agents on AlmaLinux 9
#
# Copyright 2013-26
# Chris Brew, Jyoti Biswal and Raja Nandakumar for UKRI 
#  Science and Technology Facilities Council
# Andrew McNab for the University of Manchester
# 
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
# 
#     http://www.apache.org/licenses/LICENSE-2.0
# 
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
#
# Build with:
#
# cd dune-justin
# containers/build-justin-container
#
# Run agents with provided systemd .service files
#

FROM almalinux:9
ARG DUNEJUSTIN_ID=1026

# Setup dunejustin, yum files, and update the base OS
RUN useradd --uid ${DUNEJUSTIN_ID} --user-group dunejustin
RUN dnf install -y epel-release
RUN dnf config-manager --set-enabled crb
RUN yum -y install \
 https://research.cs.wisc.edu/htcondor/repo/24.x/htcondor-release-current.el9.noarch.rpm
## Nasty hack to get 10.0 not really 10.x!
#RUN sed -i 's/10.x/10.0/' /etc/yum.repos.d/htcondor*.repo
#RUN curl https://research.cs.wisc.edu/htcondor/repo/keys/HTCondor-10.0-Key \
#  > /etc/pki/rpm-gpg/RPM-GPG-KEY-HTCondor-10.0
RUN yum update -y

# Install the RPMs we need
RUN yum install -y git joe util-linux-user iproute
#RUN yum install -y mariadb-server
RUN yum install -y mariadb python3-PyMySQL python3-pyyaml
RUN yum install -y make which nano procps-ng python3-pip
RUN yum install -y python3-devel gcc swig openssl-devel
RUN yum install -y gfal2-all python3-gfal2
RUN yum install -y mariadb-java-client.noarch python3-jinja2

RUN yum install -y httpd mod_ssl certbot
# Force prefork rather than a threaded mpm module
RUN sed -i -e 's:^LoadModule mpm.*:#&:' -e \
 's:^#LoadModule mpm_prefork_module.*:LoadModule mpm_prefork_module modules/mod_mpm_prefork.so:' \
 /etc/httpd/conf.modules.d/00-mpm.conf 
# The container image mod_ssl does not have a %post to generate these files:
RUN ln -sf /etc/grid-security/justin.cert.pem /etc/pki/tls/certs/localhost.crt
RUN ln -sf /etc/grid-security/justin.key.pem /etc/pki/tls/private/localhost.key
RUN yum install -y python3-mod_wsgi

RUN yum install -y python3-markdown
RUN yum install -y munge

# Install an updatable snapshot of the current CA files
COPY containers/trustanchors.repo /etc/yum.repos.d/
RUN yum install -y ca_policy_igtf-classic

# Install the logstash repo and logstash
COPY containers/logstash.repo /etc/yum.repos.d/logstash.repo
RUN yum install -y sudo logstash
RUN LS_JAVA_OPTS="-Xms2g -Xmx2g" /usr/share/logstash/bin/logstash-plugin install logstash-output-opensearch
# ABOVE FAILS WITH Error: Your application used more memory than the safety cap of 1G.
# CAUSING THE WHOLE CONTAINER BUILD TO FAIL

# We only install crond for the automatic update of VOMS proxies
# Unless we have another use for it, it can go away when they do
# /usr/sbin/crond has to be started by each /usr/sbin/start-justin-* script
RUN yum install -y cronie voms-clients-cpp
COPY agents/justin-create-x509-proxies /etc/cron.daily/
RUN mkdir -p /etc/grid-security/vomsdir/dune /etc/vomses
RUN /bin/echo -e '/DC=org/DC=incommon/C=US/ST=Illinois/O=Fermi Forward Discovery Group, LLC/CN=voms1.fnal.gov\n/C=US/O=Internet2/CN=InCommon RSA IGTF Server CA 3' >/etc/grid-security/vomsdir/dune/voms1.fnal.gov.lsc
RUN /bin/echo -e '/DC=org/DC=incommon/C=US/ST=Illinois/O=Fermi Forward Discovery Group, LLC/CN=voms2.fnal.gov\n/C=US/O=Internet2/CN=InCommon RSA IGTF Server CA 3' >/etc/grid-security/vomsdir/dune/voms2.fnal.gov.lsc
RUN /bin/echo -e '"dune" "voms1.fnal.gov" "15042" "/DC=org/DC=incommon/C=US/ST=Illinois/O=Fermi Forward Discovery Group, LLC/CN=voms1.fnal.gov" "dune"' >/etc/vomses/dune-voms1.fnal.gov
RUN /bin/echo -e '"dune" "voms2.fnal.gov" "15042" "/DC=org/DC=incommon/C=US/ST=Illinois/O=Fermi Forward Discovery Group, LLC/CN=voms2.fnal.gov" "dune"' >/etc/vomses/dune-voms2.fnal.gov

# With HTCondor 10.x this pulls in condor itself and the voms clients
RUN yum install -y python3-condor

# Some things do not have suitable RPMs. We need to keep MetaCat and Rucio 
# numbers in sync with production DUNE versions in Spack.
RUN pip3 install rucio-clients==38.5.1
RUN pip3 install metacat-client==4.1.4
RUN pip3 install pygal==3.0.0

# We want recent version with Chris Haen's X.509 proxy updates
# Needs python3-devel gcc swig openssl-devel RPMs
RUN pip3 install M2Crypto==0.46.2

# Copy justIN scripts and configs into place
COPY database/justin-check-db            /usr/sbin/
COPY agents/justin-info-collector        /usr/sbin/
COPY agents/justin-finder                /usr/sbin/
COPY agents/justin-registration          /usr/sbin/
COPY agents/justin-job-logs              /usr/sbin/
COPY agents/justin-job-factory           /usr/sbin/
COPY agents/justin-write-logstash-config /usr/sbin/

RUN  mkdir -p             /opt/rucio/etc/
COPY containers/rucio.cfg /opt/rucio/etc/rucio.cfg
RUN /bin/echo "client_x509_proxy = /tmp/x509up_u${DUNEJUSTIN_ID}" >>/opt/rucio/etc/rucio.cfg

RUN mkdir -p /var/lib/justin
COPY agents/justin-wrapper-job.py        /var/lib/justin/
COPY agents/justin-wrapper-job.start.sh  /var/lib/justin/
COPY agents/justin-wrapper-job.finish.sh /var/lib/justin/
COPY agents/justin-get-file              /var/lib/justin/

RUN mkdir /usr/lib/python3.9/site-packages/justin
COPY modules/       /usr/lib/python3.9/site-packages/justin/

RUN mkdir -p /var/www/wsgi/ /var/www/html/docs/
RUN mkdir -p /var/run/justin/last-updates/ 

COPY services/justin-wsgi-import-script /var/www/wsgi/
COPY services/justin-wsgi-ui            /var/www/wsgi/
COPY services/justin-wsgi-allocator     /var/www/wsgi/
COPY services/httpd.justin.conf         /etc/httpd/conf.d/
COPY dashboard/justin-get-output        /var/lib/justin/
COPY dashboard/justin-update-docs       /var/lib/justin/
COPY dashboard/justin-wsgi-dashboard    /var/www/wsgi/
COPY dashboard/*.png                    /var/www/html/
COPY dashboard/*.pdf                    /var/www/html/
COPY dashboard/*.js                     /var/www/html/

# If adding new file types to docs, change justin-update-docs too!
COPY docs/*.md                          /var/www/html/docs/
COPY *.md                               /var/www/html/docs/

COPY containers/02_dune_condor.conf     /etc/condor/config.d/
COPY containers/justin-client.cnf       /etc/my.cnf.d/

#COPY containers/start-justin-mariadb        /usr/sbin/
COPY containers/start-justin-httpd          /usr/sbin/
COPY containers/start-justin-finder         /usr/sbin/
COPY containers/start-justin-registration   /usr/sbin/
COPY containers/start-justin-job-logs       /usr/sbin/
COPY containers/start-justin-job-factory    /usr/sbin/
COPY containers/start-justin-info-collector /usr/sbin/
COPY containers/start-justin-shell          /usr/sbin/
COPY containers/start-justin-logstash       /usr/sbin/


# For Logstash
RUN mkdir -p /etc/logstash/justin/templates
COPY containers/jvm.options                      /etc/logstash/jvm.options 
COPY containers/01-justin-events.template        /etc/logstash/justin/templates
COPY containers/justindb.query                   /var/lib/justin/logstash/justindb.query
COPY containers/02-justin-jobs.template          /etc/logstash/justin/templates
COPY containers/justindb_query_OpenSearch.py     /usr/sbin/
COPY containers/pipelines.yml                    /etc/logstash 

