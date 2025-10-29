#!/usr/bin/env python3
"""
Test script for the Top Products Analytics endpoint.

This script demonstrates how to test the /analytics/top-products endpoint
with different parameters and validates the response structure.
"""

import asyncio
import json
from datetime import date, timedelta
from typing import Dict, Any

import httpx


class TopProductsAPITester:
    """Test class for Top Products Analytics API."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.endpoint = f"{base_url}/api/v1/analytics/top-products"

    async def test_basic_request(self) -> Dict[str, Any]:
        """Test basic request without parameters (last 30 days, top 10)."""
        print("🧪 Testing basic request (default parameters)...")

        async with httpx.AsyncClient() as client:
            response = await client.get(self.endpoint)

            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! Retrieved {len(data['data'])} products")
                print(f"Analysis period: {data['analysis_period']}")
                print(
                    f"Total products analyzed: {data['total_products_analyzed']}")

                if data['data']:
                    top_product = data['data'][0]
                    print(
                        f"Top product: {top_product['product_name']} (Revenue: R$ {top_product['total_revenue']})")

                return data
            else:
                print(f"❌ Error: {response.text}")
                return {}

    async def test_with_date_range(self) -> Dict[str, Any]:
        """Test request with specific date range."""
        print("\n🧪 Testing with date range (last 7 days)...")

        end_date = date.today()
        start_date = end_date - timedelta(days=7)

        params = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "limit": 5
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.endpoint, params=params)

            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(
                    f"✅ Success! Retrieved {len(data['data'])} products for last 7 days")
                return data
            else:
                print(f"❌ Error: {response.text}")
                return {}

    async def test_with_store_filter(self) -> Dict[str, Any]:
        """Test request with store filter."""
        print("\n🧪 Testing with store filter (store_id=1)...")

        params = {
            "store_id": 1,
            "limit": 3
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.endpoint, params=params)

            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(
                    f"✅ Success! Retrieved {len(data['data'])} products for store 1")
                return data
            else:
                print(f"❌ Error: {response.text}")
                return {}

    async def test_with_channel_filter(self) -> Dict[str, Any]:
        """Test request with channel filter."""
        print("\n🧪 Testing with channel filter (channel=ONLINE)...")

        params = {
            "channel": "ONLINE",
            "limit": 5
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.endpoint, params=params)

            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(
                    f"✅ Success! Retrieved {len(data['data'])} products for ONLINE channel")
                return data
            else:
                print(f"❌ Error: {response.text}")
                return {}

    async def test_by_category(self) -> Dict[str, Any]:
        """Test top products by category endpoint."""
        print("\n🧪 Testing top products by category...")

        endpoint = f"{self.base_url}/api/v1/analytics/top-products/by-category"
        params = {
            "limit_per_category": 3
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(endpoint, params=params)

            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                categories = data['data']
                print(
                    f"✅ Success! Retrieved products for {len(categories)} categories")

                for category, products in categories.items():
                    print(f"  {category}: {len(products)} products")

                return data
            else:
                print(f"❌ Error: {response.text}")
                return {}

    async def test_performance_trends(self) -> Dict[str, Any]:
        """Test product performance trends endpoint."""
        print("\n🧪 Testing product performance trends...")

        endpoint = f"{self.base_url}/api/v1/analytics/products/performance-trends"
        params = {
            "product_ids": "1,2,3",
            "group_by": "week"
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(endpoint, params=params)

            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                products = data['data']
                print(
                    f"✅ Success! Retrieved trends for {len(products)} products")

                for product in products:
                    trends_count = len(product['trends'])
                    print(
                        f"  {product['product_name']}: {trends_count} data points")

                return data
            else:
                print(f"❌ Error: {response.text}")
                return {}

    async def test_error_cases(self):
        """Test error cases and validation."""
        print("\n🧪 Testing error cases...")

        # Test invalid date range
        print("Testing invalid date range...")
        params = {
            "start_date": "2025-10-29",
            "end_date": "2025-10-01"  # End before start
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.endpoint, params=params)
            print(
                f"Invalid date range - Status: {response.status_code} (expected 400)")

        # Test invalid limit
        print("Testing invalid limit...")
        params = {
            "limit": 150  # Over maximum
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.endpoint, params=params)
            print(
                f"Invalid limit - Status: {response.status_code} (expected 422)")

    async def validate_response_structure(self, data: Dict[str, Any]) -> bool:
        """Validate the response structure matches the Pydantic model."""
        print("\n🔍 Validating response structure...")

        required_fields = ["data", "filters",
                           "total_products_analyzed", "analysis_period"]

        for field in required_fields:
            if field not in data:
                print(f"❌ Missing field: {field}")
                return False

        if data["data"]:
            product = data["data"][0]
            product_fields = [
                "product_id", "product_code", "product_name",
                "total_orders", "total_revenue", "avg_price"
            ]

            for field in product_fields:
                if field not in product:
                    print(f"❌ Missing product field: {field}")
                    return False

        print("✅ Response structure is valid!")
        return True

    async def run_all_tests(self):
        """Run all tests."""
        print("🚀 Starting Top Products Analytics API Tests")
        print("=" * 60)

        # Test basic functionality
        basic_result = await self.test_basic_request()
        if basic_result:
            await self.validate_response_structure(basic_result)

        # Test with different parameters
        await self.test_with_date_range()
        await self.test_with_store_filter()
        await self.test_with_channel_filter()

        # Test related endpoints
        await self.test_by_category()
        await self.test_performance_trends()

        # Test error cases
        await self.test_error_cases()

        print("\n🎉 All tests completed!")


async def main():
    """Main function to run the tests."""
    print("Top Products Analytics API Tester")
    print("Make sure the FastAPI server is running on http://localhost:8000")
    print()

    # Check if server is running
    try:
        async with httpx.AsyncClient() as client:
            health_response = await client.get("http://localhost:8000/api/v1/health")
            if health_response.status_code == 200:
                print("✅ Server is running and healthy!")
                print()
            else:
                print("⚠️ Server is running but health check failed")
                print()
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Please start the FastAPI server first:")
        print("cd backend && uvicorn app.main:app --reload")
        return

    # Run tests
    tester = TopProductsAPITester()
    await tester.run_all_tests()


if __name__ == "__main__":
    # Install required packages:
    # pip install httpx
    asyncio.run(main())
