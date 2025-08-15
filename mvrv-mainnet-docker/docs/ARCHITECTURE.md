# MVRV System Architecture

## Overview

The MVRV (Market Value to Realized Value) system is a production-ready cryptocurrency data processing pipeline that computes hourly and daily MVRV ratios for Bitcoin and Solana using **mainnet-only data sources**. The system is designed with scalability, fault tolerance, and modularity in mind.

## System Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Bitcoin       │    │   Solana        │    │   Data          │
│   Mainnet       │    │   Mainnet       │    │   Processing    │
│   (RPC/Node)    │    │   (RPC/Node)    │    │   Pipeline      │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                       │                       │
          ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Adapter Layer                                │
│  ┌─────────────────┐              ┌─────────────────┐        │
│  │ Bitcoin         │              │ Solana          │        │
│  │ Adapters        │              │ Adapters        │        │
│  └─────────────────┘              └─────────────────┘        │
└─────────────────────────────────────────────────────────────────┘
          │                       │                       │
          ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Core Processing                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐│
│  │ Price           │  │ Supply          │  │ Realized Cap    ││
│  │ Calculation     │  │ Calculation     │  │ Calculation     ││
│  └─────────────────┘  └─────────────────┘  └─────────────────┘│
└─────────────────────────────────────────────────────────────────┘
          │                       │                       │
          ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MVRV Computation                            │
│                    MVRV = Market Cap / Realized Cap            │
└─────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Data Storage                                │
│                    TimescaleDB (PostgreSQL)                    │
└─────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    API Layer                                   │
│                    FastAPI + REST Endpoints                    │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Data Source Layer

#### Bitcoin Mainnet Integration
- **Bitcoin Core RPC Client**: Direct communication with Bitcoin Core full node
- **UTXO Set Analysis**: Retrieves current UTXO state using `gettxoutsetinfo`
- **Block Analysis**: Processes recent blocks for transaction activity and fee data
- **Price Derivation**: Calculates price from on-chain metrics (transaction volume, fees, mempool activity)

#### Solana Mainnet Integration
- **Solana JSON-RPC Client**: Direct communication with Solana validator/RPC node
- **AMM Pool Analysis**: Reads Raydium and Orca SOL/USDC pool states for price discovery
- **Network Performance Metrics**: Uses `getRecentPerformanceSamples` for activity indicators
- **Supply Tracking**: Monitors total supply using `getSupply` RPC method

### 2. Adapter Layer

The adapter layer provides a unified interface for both chains:

```python
# Common interface for all chains
def get_price_points(ts: datetime, interval: str) -> List[Tuple[datetime, float]]
def get_supply_points(ts: datetime, interval: str) -> List[Tuple[datetime, float]]
def get_realized_points(ts: datetime, interval: str) -> List[Tuple[datetime, float]]
```

**Key Features:**
- **Chain-Agnostic Design**: Same interface for Bitcoin and Solana
- **Fallback Mechanisms**: Multiple price derivation methods with graceful degradation
- **Error Handling**: Comprehensive error handling with structured logging
- **Rate Limiting**: Built-in request throttling and timeout management

### 3. Data Processing Pipeline

#### Hourly Computation
1. **Data Retrieval**: Fetch current price, supply, and realized cap from mainnet
2. **Market Cap Calculation**: `Market Cap = Price × Supply`
3. **MVRV Computation**: `MVRV = Market Cap / Realized Cap`
4. **Data Storage**: Store results in time-series optimized database

#### Daily Aggregation
1. **Historical Data Collection**: Aggregate hourly data points for the day
2. **Statistical Aggregation**: Calculate daily averages, last values, or custom metrics
3. **Data Consistency**: Ensure data integrity across time periods

### 4. Storage Layer

#### TimescaleDB Design
- **Hypertables**: Optimized for time-series data with automatic partitioning
- **Indexing Strategy**: Composite indexes on (chain, timestamp) for fast queries
- **Data Retention**: Configurable retention policies for historical data
- **Compression**: Automatic compression of older data for storage efficiency

#### Schema Design
```sql
-- Prices table
CREATE TABLE prices (
    chain VARCHAR(3) NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    price_usd DECIMAL(20,8) NOT NULL,
    PRIMARY KEY (chain, ts)
);

-- Supply table
CREATE TABLE supply (
    chain VARCHAR(3) NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    supply DECIMAL(30,8) NOT NULL,
    PRIMARY KEY (chain, ts)
);

-- Realized Cap table
CREATE TABLE realized_cap (
    chain VARCHAR(3) NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    realized_cap_usd DECIMAL(30,2) NOT NULL,
    PRIMARY KEY (chain, ts)
);

-- MVRV table
CREATE TABLE mvrv (
    chain VARCHAR(3) NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    mvrv DECIMAL(10,6) NOT NULL,
    PRIMARY KEY (chain, ts)
);
```

### 5. API Layer

#### FastAPI Implementation
- **RESTful Endpoints**: Standard HTTP methods for data access
- **Real-time Data**: Latest MVRV values with sub-second response times
- **Historical Queries**: Flexible time range and interval selection
- **Data Validation**: Pydantic models for request/response validation

#### Endpoint Design
```
GET /health                    # System health check
GET /mvrv/{chain}/latest      # Latest MVRV for specific chain
GET /mvrv/{chain}/history     # Historical MVRV data
```

### 6. Worker System

#### APScheduler Integration
- **Cron-like Scheduling**: Configurable hourly and daily execution
- **Job Persistence**: Survives container restarts
- **Error Recovery**: Automatic retry logic with exponential backoff
- **Monitoring**: Comprehensive logging and metrics collection

## Data Flow

### 1. Real-time Data Collection
```
Mainnet Node → RPC Client → Adapter → Data Validation → Processing Pipeline
```

### 2. Batch Processing
```
Scheduled Trigger → Data Collection → MVRV Calculation → Database Storage → API Update
```

### 3. Data Retrieval
```
API Request → Query Optimization → Database Query → Response Serialization → Client
```

## Design Decisions & Rationale

### 1. Mainnet-Only Data Sourcing

**Decision**: All data must come directly from blockchain mainnets
**Rationale**: 
- Eliminates dependency on third-party data providers
- Ensures data authenticity and integrity
- Provides real-time access to on-chain metrics
- Aligns with decentralization principles

**Implementation**:
- Bitcoin Core RPC integration for UTXO and block data
- Solana JSON-RPC for account states and pool data
- No external price APIs or data aggregators

### 2. Modular Adapter Architecture

**Decision**: Separate adapters for each blockchain
**Rationale**:
- Enables easy addition of new chains
- Maintains separation of concerns
- Facilitates independent testing and development
- Allows chain-specific optimizations

### 3. Time-Series Database

**Decision**: TimescaleDB over traditional databases
**Rationale**:
- Optimized for time-series data patterns
- Automatic partitioning and compression
- PostgreSQL compatibility
- Excellent performance for time-range queries

### 4. Docker Containerization

**Decision**: Full containerization with Docker Compose
**Rationale**:
- Consistent deployment across environments
- Easy scaling and orchestration
- Isolated dependencies
- Simplified development and testing

### 5. Structured Logging

**Decision**: Structured logging with structured-log
**Rationale**:
- Machine-readable log format
- Easy integration with monitoring systems
- Consistent log structure across components
- Better debugging and troubleshooting

## Scalability Considerations

### 1. Horizontal Scaling
- **Stateless API**: Can run multiple instances behind load balancer
- **Worker Scaling**: Multiple worker instances for parallel processing
- **Database Sharding**: Chain-based sharding for large datasets

### 2. Performance Optimization
- **Database Indexing**: Optimized indexes for common query patterns
- **Caching Layer**: Redis integration for frequently accessed data
- **Connection Pooling**: Efficient database connection management
- **Async Processing**: Non-blocking I/O for better throughput

### 3. Fault Tolerance
- **Circuit Breakers**: Prevents cascade failures
- **Retry Logic**: Exponential backoff with jitter
- **Health Checks**: Continuous monitoring of system components
- **Graceful Degradation**: Fallback mechanisms for critical failures

## Security Considerations

### 1. API Security
- **Rate Limiting**: Prevents abuse and DoS attacks
- **Input Validation**: Comprehensive request validation
- **CORS Configuration**: Controlled cross-origin access
- **Authentication**: JWT-based authentication (extensible)

### 2. Data Security
- **Encryption at Rest**: Database encryption for sensitive data
- **Network Security**: TLS encryption for all communications
- **Access Control**: Role-based access control (RBAC)
- **Audit Logging**: Comprehensive audit trail

## Monitoring & Observability

### 1. Metrics Collection
- **Performance Metrics**: Response times, throughput, error rates
- **Business Metrics**: MVRV values, data freshness, processing latency
- **Infrastructure Metrics**: CPU, memory, disk usage

### 2. Alerting
- **Threshold-based Alerts**: Automatic notifications for anomalies
- **Health Check Alerts**: Immediate notification of system failures
- **Performance Alerts**: Degradation detection and notification

### 3. Logging Strategy
- **Structured Logging**: Consistent format for easy parsing
- **Log Levels**: Appropriate verbosity for different environments
- **Log Aggregation**: Centralized log collection and analysis

## Future Enhancements

### 1. Additional Chains
- **Ethereum**: Smart contract-based metrics
- **Cardano**: UTXO-based calculations
- **Polkadot**: Multi-chain ecosystem support

### 2. Advanced Analytics
- **Machine Learning**: Predictive MVRV modeling
- **Statistical Analysis**: Advanced statistical indicators
- **Visualization**: Real-time dashboards and charts

### 3. Enterprise Features
- **Multi-tenancy**: Support for multiple organizations
- **Advanced Security**: OAuth2, SAML integration
- **Compliance**: GDPR, SOC2 compliance features

## Conclusion

The MVRV system architecture demonstrates enterprise-grade design principles with a focus on:
- **Mainnet-only data sourcing** for authenticity
- **Modular design** for maintainability and extensibility
- **Production-ready infrastructure** with Docker and TimescaleDB
- **Comprehensive monitoring** and observability
- **Security-first approach** with proper access controls

This architecture provides a solid foundation for cryptocurrency data processing while maintaining the flexibility to adapt to new requirements and blockchain networks.
