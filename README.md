# SafeBank

A small bank with fake money, built to practise secure payments, microservices and DevOps.

It answers one question: **what should happen when something goes wrong?** A stolen password, a scammer, a dishonest employee, a stopped service or a broken release.

> This is a learning project. It is not ready for real money.

## What it protects against

| Problem | What SafeBank does |
|---|---|
| A stolen password | Every personal payment needs a fingerprint, face or device PIN (passkey) |
| Someone changes the amount or receiver | The signature covers the payment ID, sender, receiver and amount |
| One dishonest employee | The maker cannot approve his own company payment. A checker must sign it |
| A scammer asks for money quickly | Large totals to a new person wait 30 minutes and can be cancelled |
| Clicking Pay twice | The same payment ID never moves money twice |
| A service stops during a payment | The money stays reserved, and a worker finishes the payment later |
| The fraud check is not available | No money is sent until it is back |

## Architecture

```mermaid
flowchart LR
    U([Browser]) --> W[Website<br/>Next.js]
    W --> A[Auth<br/>login, passkeys]
    W --> P[Payment<br/>controls each payment]
    P --> A
    P --> G[Guard<br/>fraud rules]
    P --> L[Ledger<br/>balances]
    K[Recovery worker] --> G
    K --> L
    A --> AD[(auth_db)]
    P --> PD[(payment_db)]
    K --> PD
    G --> GD[(guard_db)]
    L --> LD[(safebank)]
    A --> R[(Redis)]
    G --> R
```

- **Ledger** is the only service that changes balances. Callers need a secret key.
- **Each service has its own database.** They talk to each other only through APIs.
- **Money is stored in whole paise**, never in decimals.

## How a payment works

```mermaid
sequenceDiagram
    actor Ravi
    participant Payment
    participant Auth
    participant Ledger
    participant Guard
    Ravi->>Payment: Pay Aman Rs 20, signed with PIN
    Payment->>Auth: Is this signature correct?
    Auth-->>Payment: Yes
    Payment->>Payment: Save as PENDING
    Payment->>Ledger: Reserve Rs 20
    Payment->>Guard: Does it look safe?
    alt Allow
        Payment->>Ledger: Move the money
        Payment-->>Ravi: COMPLETED
    else Hold
        Payment-->>Ravi: HELD for 30 minutes
    else Block
        Payment->>Ledger: Give the money back
        Payment-->>Ravi: BLOCKED
    end
```

If a step fails, the payment stays saved. The worker tries again every 10 seconds, and reserving or moving the money twice has no effect.

## Built with

| Area | Tools |
|---|---|
| Services | Python, FastAPI, PostgreSQL, Redis |
| Website | Next.js, React, TypeScript |
| Security | WebAuthn passkeys, Argon2, httpOnly cookies |
| Delivery | Docker, Kubernetes, GitHub Actions |
| Monitoring | Prometheus, Grafana |

## Run it on Kubernetes

You need Docker Desktop with Kubernetes turned on.

1. Copy `.env.example` to `.env` and replace both secrets.
2. Build the images. The versions must match the files in `k8s/`.

```
docker build -t safebank-ledger:v2 services/ledger
docker build -t safebank-auth:v3 services/auth
docker build -t safebank-guard:v2 services/guard
docker build -t safebank-payment:v5 services/payment
docker build -t safebank-web:v4 web
```

3. Start everything.

```
kubectl apply -f k8s/00-namespace.yaml
kubectl create secret generic safebank-secrets --from-env-file=.env -n safebank
kubectl apply -f k8s/
kubectl get pods -n safebank
```

4. Add two accounts, then a login for the first one.

```
kubectl exec -n safebank postgres-0 -- psql -U safebank -d safebank -c "INSERT INTO accounts (owner_name, balance) VALUES ('Ravi', 50000), ('Aman', 0)"
kubectl exec -it -n safebank deploy/auth -- python -m app.create_user ravi@example.com 1
```

5. Open http://localhost:3000, log in, and add your device on the Security page.

The dashboard: `kubectl port-forward -n safebank svc/grafana 3001:3000`, then open http://localhost:3001/d/safebank

## Tests

69 tests run on every pull request, together with a build of the website image. `main` accepts only pull requests.

| Service | Tests | Examples |
|---|---|---|
| Payment | 39 | A wrong PIN moves no money, a maker cannot approve |
| Auth | 16 | A copied or reused signature is refused |
| Guard | 8 | Small payments to a new person are added up |
| Ledger | 6 | Balances, reserving and moving money |

## Things I tried on Kubernetes

| I did this | What happened |
|---|---|
| Turned Guard off during a payment | The payment waited and was finished later, only once |
| Reached the limit for a new person | The payment was held, then sent by the worker after 30 minutes |
| Restored a backup into a test database | All balances matched |

Turning Guard off also showed me a real bug. The payment was saved, but the page said "try again", so a customer could have paid twice. I fixed it and added a test.

## Known limits

- Services use separate databases but share one database password
- Ledger trusts Payment and does not check the signature again
- The first device can be added with only the password
- There is no way to recover a lost device
- A scammer who waits 24 hours after a first small payment is no longer "new"
- Backups stay on the same computer
- Alerts are visible in Prometheus but are not sent to anyone
- Releases are started by hand
