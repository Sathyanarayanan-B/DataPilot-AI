
# DataPilot AI - Business Database Knowledge

## 1. Database Overview

Database Name: DataWarehouseAnalytics
Database Type: Microsoft SQL Server

This database contains customer, product and sales information.

## 2. Tables

### dbo.fact_sales

This is the main sales transaction table.

Columns:
- order_number: Sales order identifier
- product_key: Product reference
- customer_key: Customer reference
- order_date: Date of order
- shipping_date: Shipping date
- due_date: Due date
- sales_amount: Sales transaction amount
- quantity: Number of products sold
- price: Product selling price

### dbo.dim_products

Contains product information.

Columns:
- product_key: Unique product reference
- product_id: Product identifier
- product_number: Product number
- product_name: Product name
- category_id: Category identifier
- category: Product category
- subcategory: Product subcategory
- maintenance: Maintenance information
- cost: Product cost
- product_line: Product line
- start_date: Product start date

### dbo.dim_customers

Contains customer information.

Columns:
- customer_key: Unique customer reference
- customer_id: Customer identifier
- customer_number: Customer number
- first_name: Customer first name
- last_name: Customer last name
- country: Customer country
- marital_status: Marital status
- gender: Gender
- birthdate: Customer birth date
- create_date: Customer creation date

## 3. Table Relationships

Sales and products:
dbo.fact_sales.product_key = dbo.dim_products.product_key

Sales and customers:
dbo.fact_sales.customer_key = dbo.dim_customers.customer_key

The fact_sales table connects customer and product information.

## 4. Business Metric Definitions

Total Revenue:
SUM(sales_amount)

Total Quantity Sold:
SUM(quantity)

Total Orders:
COUNT(DISTINCT order_number)

Average Selling Price:
AVG(price)

## 5. Business Question Examples

- Which product generated the highest revenue?
- Which country has the most customers?
- What are the top five customers by total sales?
- Which product category generated the highest revenue?
- What is the total quantity sold?
