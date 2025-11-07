# Dynamic Kafka Streaming

A real-time adaptive content streaming platform built with **Apache Kafka** and **Python**, supporting dynamic topic creation & management, multi-threaded producers, and real-time consumer subscriptions with a simple database-backed frontend.

## Features

- **Automatic Topic Creation:** Uses Kafka Admin API & database triggers to create/update/deactivate topics in real time.
- **Multi-Threaded Producers:** Handles live data ingestion through Publisher, Input Listener, and Topic Watcher threads.
- **Real-Time Consumers:** Dynamically subscribe/unsubscribe and consume data from active topics.
- **Central Database:** Manages topic metadata & user subscriptions (SQLite/MySQL).
- **Basic Frontend:** Visualizes current topics and user-topic subscriptions.
- **Admin Panel:** Approves/rejects topics, updating database and Kafka.

## Technology Stack

- **Python 3.x**
- **Apache Kafka**
- **SQLite or MySQL**
- **Flask / FastAPI / Sockets**
- **kafka-python, Kafka Admin API**

## Architecture Overview

1. **Producer:**  
   - Publisher Thread: Publishes messages to Kafka topics.
   - Input Listener Thread: Listens for new data.
   - Topic Watcher Thread: Creates Kafka topics as approved in the database.

2. **Kafka Broker:**  
   - Central streaming pipeline (auto topic creation disabled).

3. **Consumers:**  
   - Fetch active topics from database.
   - Subscribe/unsubscribe dynamically via API.

4. **Admin & Database:**  
   - Stores topic metadata and user-topic subscriptions.
   - Approves/rejects topics and triggers producer changes.

## Database Tables

- `topics`: Stores topic details & approval status.
- `user_subscriptions`: Maps users to topics.

## Setup

1. Clone this repo
2. Set up Kafka broker (local or server)
3. Configure database (SQLite/MySQL)
4. Install dependencies:

