for i in $(seq 56); do grep -q ALLDONE $1 && break; sleep 2; done; cat $1
