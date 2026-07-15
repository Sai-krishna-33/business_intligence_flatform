# ER Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    PRODUCTS ||--o{ ORDER_ITEMS : contains
    ORDERS ||--o{ ORDER_ITEMS : includes
    ORDERS ||--o{ PAYMENTS : has
    ORDERS ||--o{ SHIPPING : ships
    ORDERS ||--o{ RETURNS : records

    CUSTOMERS {
        int customer_id PK
        string first_name
        string last_name
        string gender
        int age
        string email
        string phone
        string city
        string state
        string country
        date registration_date
    }

    PRODUCTS {
        int product_id PK
        string product_name
        string category
        string sub_category
        string brand
        decimal cost_price
        decimal selling_price
    }

    ORDERS {
        int order_id PK
        int customer_id FK
        date order_date
        string order_status
    }

    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
        decimal discount
        decimal total_amount
    }

    PAYMENTS {
        int payment_id PK
        int order_id FK
        string payment_method
        string payment_status
        date payment_date
    }

    SHIPPING {
        int shipping_id PK
        int order_id FK
        string shipping_mode
        decimal shipping_cost
        date ship_date
        date delivery_date
    }

    RETURNS {
        int return_id PK
        int order_id FK
        string return_reason
        string return_date
        decimal refund_amount
    }
```
