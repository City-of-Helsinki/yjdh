#!/bin/bash

set -e

# Wait for the database
if [[ -z "$SKIP_DATABASE_CHECK" || "$SKIP_DATABASE_CHECK" = "0" ]]; then
    until nc -z -v -w30 "${DATABASE_HOST}" "${DATABASE_PORT-5432}"
    do
        echo "Waiting for postgres database connection..."
        sleep 1
    done
    echo "Database is up!"
fi

# Apply database migrations
if [[ "$APPLY_MIGRATIONS" = "1" ]]; then
    echo "Applying database migrations..."
    ./manage.py migrate --noinput
fi

# Compile translations on startup
if [[ "$COMPILE_TRANSLATIONS" = "1" ]]; then
    echo "Compiling translations..."
    ./manage.py compilemessages --ignore .venv
fi

# Create admin user. Generate password if there isn't one in the
# environment variables. Password is not printed to log, but needs to be
# changed at the pod command line
if [[ "$CREATE_SUPERUSER" = "1" ]]; then
    if [[ "$ADMIN_USER_PASSWORD" ]]; then
        DJANGO_SUPERUSER_PASSWORD=$ADMIN_USER_PASSWORD \
            DJANGO_SUPERUSER_USERNAME=admin \
            DJANGO_SUPERUSER_EMAIL=admin@hel.ninja \
            python /app/manage.py createsuperuser --noinput || true
    else
        DJANGO_SUPERUSER_PASSWORD=admin \
            DJANGO_SUPERUSER_USERNAME=admin \
            DJANGO_SUPERUSER_EMAIL=admin@hel.ninja \
            python /app/manage.py createsuperuser --noinput || true
    fi
fi

# Create Summer Voucher Configuration if requested
if [[ "$CREATE_SUMMERVOUCHER_CONFIGURATION_2026" = "1" ]]; then
    echo "Creating Summer Voucher Configuration for 2026..."
    ./manage.py create_summervoucher_configuration --year 2026 || true
fi

if [[ "$CREATE_SUMMERVOUCHER_CONFIGURATION_CURRENT_YEAR" = "1" ]]; then
    echo "Creating Summer Voucher Configuration for current year..."
    ./manage.py create_summervoucher_configuration || true
fi

# Ensure Email Templates exist if requested
if [[ "$ENSURE_EMAIL_TEMPLATES" = "1" ]]; then
    echo "Ensuring EmailTemplates exist..."
    ./manage.py ensure_email_templates || true
fi

# Load handler message templates
if [[ "$LOAD_HANDLER_MESSAGE_TEMPLATES" = "1" ]]; then
  echo "Loading handler message templates..."
  ./manage.py load_handler_message_templates || true
fi

# Start server
if [[ "$#" -gt 0 ]]; then
    "$@"
elif [[ "$DEV_SERVER" = "1" ]]; then
    python -Wd ./manage.py runserver 0.0.0.0:8000
else
    uwsgi --ini .prod/uwsgi.ini
fi
