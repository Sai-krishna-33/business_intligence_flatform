# Data Cleaning Report

## Overview
This report summarizes the data quality and transformation steps applied to the raw e-commerce datasets.

## Quality Summary

| Dataset | Rows Before | Rows After | Duplicates Removed | Missing Values Handled | Invalid Records Removed |
|---|---:|---:|---:|---:|---:|
| customers | 10000 | 10000 | 0 | 0 | 0 |
| products | 2000 | 2000 | 0 | 0 | 0 |
| orders | 50000 | 50000 | 0 | 0 | 0 |
| order_items | 120000 | 120000 | 0 | 0 | 0 |
| payments | 50000 | 50000 | 0 | 0 | 0 |
| shipping | 50000 | 50000 | 0 | 0 | 0 |
| returns | 5000 | 5000 | 0 | 0 | 0 |

## Data Type Summary

The type changes below show the before and after structure for each dataset.

### customers

- Before: customer_id=int64, first_name=str, last_name=str, gender=str, age=int64, email=str, phone=str, city=str, state=str, country=str, registration_date=str
- After: customer_id=int64, first_name=str, last_name=str, gender=str, age=int64, email=str, phone=str, city=str, state=str, country=str, registration_date=datetime64[us]

### products

- Before: product_id=int64, product_name=str, category=str, sub_category=str, brand=str, cost_price=float64, selling_price=float64
- After: product_id=int64, product_name=str, category=str, sub_category=str, brand=str, cost_price=float64, selling_price=float64

### orders

- Before: order_id=int64, customer_id=int64, order_date=str, order_status=str
- After: order_id=int64, customer_id=int64, order_date=datetime64[us], order_status=str

### order_items

- Before: order_item_id=int64, order_id=int64, product_id=int64, quantity=int64, unit_price=float64, discount=float64, total_amount=float64
- After: order_item_id=int64, order_id=int64, product_id=int64, quantity=int64, unit_price=float64, discount=float64, total_amount=float64

### payments

- Before: payment_id=int64, order_id=int64, payment_method=str, payment_status=str, payment_date=str
- After: payment_id=int64, order_id=int64, payment_method=str, payment_status=str, payment_date=datetime64[us]

### shipping

- Before: shipping_id=int64, order_id=int64, shipping_mode=str, shipping_cost=float64, ship_date=str, delivery_date=str
- After: shipping_id=int64, order_id=int64, shipping_mode=str, shipping_cost=float64, ship_date=datetime64[us], delivery_date=datetime64[us]

### returns

- Before: return_id=int64, order_id=int64, return_reason=str, return_date=str, refund_amount=float64
- After: return_id=int64, order_id=int64, return_reason=str, return_date=datetime64[us], refund_amount=float64
