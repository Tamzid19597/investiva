#!/usr/bin/env python3
"""
Seed data for Investiva Financial Planner
Loads 20+ popular ETF instruments with allocation data
"""

import os
import json
import sys
import boto3
from botocore.exceptions import ClientError
from pydantic import ValidationError
from dotenv import load_dotenv
from src.schemas import InstrumentCreate

# -------------------------------------------------------------------
# 🔥 FORCE UTF-8 (Windows Safe)
# -------------------------------------------------------------------
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

# -------------------------------------------------------------------
# LOAD ENV
# -------------------------------------------------------------------
load_dotenv(override=True)

cluster_arn = os.environ.get("AURORA_CLUSTER_ARN")
secret_arn = os.environ.get("AURORA_SECRET_ARN")
database = os.environ.get("AURORA_DATABASE", "investiva")
region = os.environ.get("DEFAULT_AWS_REGION", "us-east-1")

if not cluster_arn or not secret_arn:
    print("❌ Missing AURORA_CLUSTER_ARN or AURORA_SECRET_ARN in .env file")
    sys.exit(1)

# Force UTF-8 for boto child processes if any
os.environ["PYTHONIOENCODING"] = "utf-8"

client = boto3.client("rds-data", region_name=region)

# -------------------------------------------------------------------
# INSTRUMENT DATA (UNCHANGED FROM YOUR VERSION)
# -------------------------------------------------------------------

# (Your full INSTRUMENTS list goes here unchanged)
# ⬇️ KEEP YOUR EXISTING INSTRUMENTS ARRAY EXACTLY AS IS ⬇️

INSTRUMENTS = [...]
# ⬆️ Replace [...] with your full instrument list (unchanged)


# -------------------------------------------------------------------
# DATABASE INSERT
# -------------------------------------------------------------------
def insert_instrument(instrument_data):
    """Insert a single instrument with validation"""

    try:
        instrument = InstrumentCreate(**instrument_data)
    except ValidationError as e:
        print(f"    ❌ Validation error: {e}")
        return False

    validated = instrument.model_dump()

    sql = """
        INSERT INTO instruments (
            symbol, name, instrument_type, current_price,
            allocation_regions, allocation_sectors, allocation_asset_class
        ) VALUES (
            :symbol, :name, :instrument_type, :current_price::numeric,
            :allocation_regions::jsonb, :allocation_sectors::jsonb, :allocation_asset_class::jsonb
        )
        ON CONFLICT (symbol) DO UPDATE SET
            name = EXCLUDED.name,
            instrument_type = EXCLUDED.instrument_type,
            current_price = EXCLUDED.current_price,
            allocation_regions = EXCLUDED.allocation_regions,
            allocation_sectors = EXCLUDED.allocation_sectors,
            allocation_asset_class = EXCLUDED.allocation_asset_class,
            updated_at = NOW()
    """

    try:
        client.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database,
            sql=sql,
            parameters=[
                {"name": "symbol", "value": {"stringValue": validated["symbol"]}},
                {"name": "name", "value": {"stringValue": validated["name"]}},
                {"name": "instrument_type", "value": {"stringValue": validated["instrument_type"]}},
                {"name": "current_price", "value": {"stringValue": str(validated.get("current_price", 0))}},
                {"name": "allocation_regions", "value": {"stringValue": json.dumps(validated["allocation_regions"])}},
                {"name": "allocation_sectors", "value": {"stringValue": json.dumps(validated["allocation_sectors"])}},
                {"name": "allocation_asset_class", "value": {"stringValue": json.dumps(validated["allocation_asset_class"])}},
            ],
        )
        return True

    except ClientError as e:
        message = e.response.get("Error", {}).get("Message", str(e))
        print(f"    ❌ AWS Error: {message[:120]}")
        return False

    except Exception as e:
        print(f"    ❌ Unexpected error: {e}")
        return False


# -------------------------------------------------------------------
# VALIDATION CHECK
# -------------------------------------------------------------------
def verify_allocations(instrument):
    try:
        InstrumentCreate(**instrument)
        return []
    except ValidationError as e:
        errors = []
        for error in e.errors():
            field = ".".join(str(x) for x in error["loc"])
            errors.append(f"{field}: {error['msg']}")
        return errors


# -------------------------------------------------------------------
# SAFE RECORD PARSER
# -------------------------------------------------------------------
def extract_long_value(record):
    """Safely extract numeric value from RDS response"""
    try:
        if "longValue" in record:
            return record["longValue"]
        if "stringValue" in record:
            return int(record["stringValue"])
        return 0
    except Exception:
        return 0


# -------------------------------------------------------------------
# MAIN
# -------------------------------------------------------------------
def main():
    print("🚀 Seeding Instrument Data")
    print("=" * 50)
    print(f"Loading {len(INSTRUMENTS)} instruments...")

    # -------------------------
    # VERIFY
    # -------------------------
    print("\n📊 Verifying allocation data...")
    all_valid = True

    for inst in INSTRUMENTS:
        errors = verify_allocations(inst)
        if errors:
            print(f"  ❌ {inst['symbol']}: {', '.join(errors)}")
            all_valid = False

    if not all_valid:
        print("\n❌ Invalid allocation data. Fix before continuing.")
        sys.exit(1)

    print("  ✅ All allocations valid!")

    # -------------------------
    # INSERT
    # -------------------------
    print("\n💾 Inserting instruments...")
    success_count = 0

    for index, inst in enumerate(INSTRUMENTS, start=1):
        print(f"  [{index}/{len(INSTRUMENTS)}] {inst['symbol']}")
        if insert_instrument(inst):
            print("    ✅ Success")
            success_count += 1
        else:
            print("    ❌ Failed")

    print("\n" + "=" * 50)
    print(f"{success_count}/{len(INSTRUMENTS)} instruments loaded")

    # -------------------------
    # VERIFY DB
    # -------------------------
    print("\n🔍 Verifying data...")

    try:
        response = client.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database,
            sql="SELECT COUNT(*) FROM instruments",
        )

        count_record = response["records"][0][0]
        count = extract_long_value(count_record)

        print(f"  Database now contains {count} instruments")

        sample = client.execute_statement(
            resourceArn=cluster_arn,
            secretArn=secret_arn,
            database=database,
            sql="SELECT symbol, name FROM instruments ORDER BY symbol LIMIT 5",
        )

        print("\n  Sample instruments:")
        for record in sample.get("records", []):
            symbol = record[0].get("stringValue", "")
            name = record[1].get("stringValue", "")
            print(f"    - {symbol}: {name}")

    except ClientError as e:
        print(f"  ❌ Verification error: {e}")

    except Exception as e:
        print(f"  ❌ Unexpected verification error: {e}")

    print("\n✅ Seed data loaded successfully!")
    print("\n📝 Next steps:")
    print("1. Create test user: uv run create_test_data.py")
    print("2. Test DB: uv run test_db.py")


if __name__ == "__main__":
    main()