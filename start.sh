#!/bin/bash

docker run --network host --rm -ti \
    -e RALLY_ENV_NAME="${RALLY_ENV_NAME:-openstack-v2}" \
    -v $PWD/db/:/home/rally/.rally/ \
    -v $PWD/envfile:/home/rally/envfile \
    -v $PWD/task_arguments.yaml:/home/rally/task_arguments.yaml \
    -v $PWD/images/:/images/ \
    -v $PWD/build/rally-openstack-tests/task.yaml:/home/rally/task.yaml \
    -v $PWD/build/rally-openstack-tests/scenario:/home/rally/scenario \
    -v $PWD/build/rally-openstack-tests/macro:/home/rally/macro \
    -v $PWD/build/rally-openstack-tests/plugins:/opt/rally/plugins \
    rallytest task start task.yaml --task-args-file task_arguments.yaml
