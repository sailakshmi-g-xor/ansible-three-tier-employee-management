#!/bin/bash

set -euo pipefail

BASE_URL="${1:-http://10.0.1.10}"

EMP_ID="TEST$(date +%s)$$"

CREATED=0

cleanup() {
    if [ "$CREATED" -eq 1 ]; then
        curl -fsS -X DELETE \
            "$BASE_URL/api/employees/$EMP_ID" \
            >/dev/null || true
    fi
}

trap cleanup EXIT

echo "================================"
echo "Employee Management Validation"
echo "================================"

echo "1. Checking application health"

curl -fsS "$BASE_URL/health"

echo
echo "2. Creating test employee"

curl -fsS -X POST \
    "$BASE_URL/api/employees" \
    -H "Content-Type: application/json" \
    -d "{
        \"employee_id\": \"$EMP_ID\",
        \"name\": \"Validation Employee\",
        \"email\": \"$EMP_ID@example.com\",
        \"department\": \"Testing\",
        \"designation\": \"Test Engineer\",
        \"salary\": 40000,
        \"joining_date\": \"$(date +%F)\",
        \"status\": \"Active\"
    }"

CREATED=1

echo
echo "3. Retrieving test employee"

curl -fsS "$BASE_URL/api/employees/$EMP_ID"

echo
echo "4. Updating test employee"

curl -fsS -X PUT \
    "$BASE_URL/api/employees/$EMP_ID" \
    -H "Content-Type: application/json" \
    -d "{
        \"employee_id\": \"$EMP_ID\",
        \"name\": \"Updated Employee\",
        \"email\": \"$EMP_ID@example.com\",
        \"department\": \"Testing\",
        \"designation\": \"Senior Test Engineer\",
        \"salary\": 45000,
        \"joining_date\": \"$(date +%F)\",
        \"status\": \"Active\"
    }"

echo
echo "5. Deleting test employee"

curl -fsS -X DELETE \
    "$BASE_URL/api/employees/$EMP_ID"

CREATED=0

echo
echo "6. Verifying deletion"

STATUS=$(curl -sS -o /dev/null \
    -w "%{http_code}" \
    "$BASE_URL/api/employees/$EMP_ID")

if [ "$STATUS" != "404" ]; then
    echo "Deletion verification failed"
    exit 1
fi

echo
echo "All validation requests passed."
