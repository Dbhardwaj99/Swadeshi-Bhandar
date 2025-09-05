-- Users (vendor + customer + admin for future)
create table core_user (
    id uuid primary key default gen_random_uuid(),
    username text unique not null,
    password text not null, -- (you can later switch to Supabase Auth instead)
    role text check (role in ('vendor', 'customer', 'admin')) not null,
    created_at timestamp default now()
);

-- Products
create table products (
    id bigserial primary key,
    name text not null,
    description text, -- future: show details in app
    price numeric(10,2) not null,
    unit text check (unit in ('item', 'kg', 'gm', 'litre', 'ml', 'packet', 'loose')) not null,
    stock int not null default 0,
    is_active boolean default true,
    created_at timestamp default now()
);

-- Product links (e.g., Sugar linked with Tea)
create table product_links (
    id bigserial primary key,
    product_id bigint not null references products(id) on delete cascade,
    linked_product_id bigint not null references products(id) on delete cascade,
    unique (product_id, linked_product_id) -- prevent duplicates
);

-- Future: Orders (basic skeleton, useful if client asks later)
create table orders (
    id bigserial primary key,
    user_id uuid references core_user(id),
    status text check (status in ('pending', 'confirmed', 'delivered', 'cancelled')) default 'pending',
    total_amount numeric(10,2) default 0,
    created_at timestamp default now()
);

create table order_items (
    id bigserial primary key,
    order_id bigint references orders(id) on delete cascade,
    product_id bigint references products(id),
    quantity int not null,
    price numeric(10,2) not null
);
