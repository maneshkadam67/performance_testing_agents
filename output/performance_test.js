To create a k6 script to match the load test scenarios described, we will use k6 features such as stages for ramping up users, thresholds for pass/fail criteria, and groups to define different parts of our test. Here's a k6 script illustrating how to build these scenarios for Load, Stress, Soak, and Spike tests:

```javascript
import http from 'k6/http';
import { group, check, sleep } from 'k6';
import { Rate } from 'k6/metrics';

// Thresholds
const thresholds = {
    'login': ['p(95)<2000'],
    'checkout': ['p(95)<2000'],
};

// Fake data for dynamic handling
const users = JSON.parse(open('./data/users.json')); // Assumes user data in a JSON file
const products = JSON.parse(open('./data/products.json')); // Assumes product data in a JSON file

// Custom metrics
const loginFailures = new Rate('login_failures');
const checkoutFailures = new Rate('checkout_failures');

// Test data settings
let userIndex = 0;
let productIndex = 0;

// Helper functions
function nextUser() {
    userIndex = userIndex + 1 === users.length ? 0 : userIndex + 1;
    return users[userIndex];
}

function nextProduct() {
    productIndex = productIndex + 1 === products.length ? 0 : productIndex + 1;
    return products[productIndex];
}

// Load Test
export let options = {
    stages: [
        { duration: '30m', target: 10000 }, // Ramp-up to peak load
        { duration: '2h', target: 10000 },  // Maintain peak load
    ],
    thresholds: {
        'http_req_duration{type:login}': thresholds['login'],
        'http_req_duration{type:checkout}': thresholds['checkout'],
        'login_failures': ['rate<0.05'],
        'checkout_failures': ['rate<0.05'],
    },
};

export default function () {
    const user = nextUser();
    const product = nextProduct();

    group('User Login', function () {
        const loginRes = http.post(
            'https://your-website.com/api/login',
            JSON.stringify({ email: user.email, password: user.password }),
            { tags: { type: 'login' } }
        );
        check(loginRes, {
            'login succeeded': (r) => r.status === 200,
            'login response time under 2s': (r) => r.timings.duration < 2000,
        }) || loginFailures.add(true);
    });

    sleep(Math.random() * 3 + 2); // Think time between 2-5 seconds

    group('Checkout Process', function () {
        const checkoutRes = http.post(
            `https://your-website.com/api/checkout/${product.id}`,
            null,
            { tags: { type: 'checkout' } }
        );
        check(checkoutRes, {
            'checkout succeeded': (r) => r.status === 200,
            'checkout response time under 2s': (r) => r.timings.duration < 2000,
        }) || checkoutFailures.add(true);
    });

    sleep(Math.random() * 3 + 2); // Think time between 2-5 seconds
}
```

### Adaptations for Other Tests:

- **Stress Test:** Adjust the `stages` array for ramp-up to 12,000 users over 45 minutes and hold for 1 hour.
- **Soak Test:** Set the `stages` for a steady increase to 8,000 users over 1 hour and maintain for 12 hours.
- **Spike Test:** Utilize `stages` for an immediate jump to 10,000 users and sustain for 30 minutes.

For each test type, adjust think times and thresholds per the specific scenario requirements. Workloads and user distribution will be based on the `data/users.json` and `data/products.json` files to supply dynamic data, ensuring each test reflects realistic usage conditions.