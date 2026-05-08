#!/usr/bin/env bash
#
# Copy data from cloud storage to local data directory.

source bin/setup_environment.sh

export AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_DEFAULT_REGION
aws s3 sync "$AWS_REMOTE_DATA_BUCKET" data/