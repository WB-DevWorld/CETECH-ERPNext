"""A pretend Paystack, and the place where Medusa's own messages arrive. For the journeys' machine only.

Port 9922 is Paystack: Medusa's scripts/fake-paystack.cjs sends its calls there, so none reaches the real one.
Port 9911 keeps every message Medusa sends to the Bridge and to Matlao.
Port 9933, on the containers' network, is how the journeys look at both and mark a payment as paid.
"""

import hashlib
import hmac
import itertools
import json
import sys
import threading
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAYSTACK_KEY = "sk_test_ci_never_charges"  # the made-up key of Medusa's own tests
MEDUSA_HOOK = "http://127.0.0.1:9000/hooks/payment/matlao-paystack_paystack"

payments, messages, refunds = {}, [], []
numbers = itertools.count(1)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def answer(self, status, content):
        raw = json.dumps(content).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def body(self):
        return self.rfile.read(int(self.headers.get("content-length") or 0))


class Paystack(Handler):
    def data(self, status, data):
        self.answer(status, {"status": status < 400, "message": "ok", "data": data, "meta": {"pageCount": 1}})

    def do_POST(self):
        asked = json.loads(self.body() or b"{}")
        if self.path == "/transaction/initialize":
            return self.data(200, start_payment(asked))
        if self.path == "/refund":
            refunds.append(asked)
            return self.data(200, {"status": "pending", **asked})
        self.data(200, [])

    def do_GET(self):
        path = self.path.split("?")[0]
        last = path.rsplit("/", 1)[-1]
        if path.startswith("/transaction/verify/"):
            return self.data(200 if last in payments else 404, payments.get(last))
        if path.startswith("/transaction/") and last.isdigit():
            return self.data(200, next((p for p in payments.values() if str(p["id"]) == last), None))
        self.data(200, [])


def start_payment(asked):
    reference = "ref" + uuid.uuid4().hex[:8]
    metadata = asked.get("metadata")
    payments[reference] = {
        "id": next(numbers),
        "reference": reference,
        "status": "abandoned",
        "amount": asked["amount"],
        "currency": asked.get("currency"),
        "customer": {"email": asked["email"]},
        "metadata": json.loads(metadata) if isinstance(metadata, str) else metadata,
        "domain": "test",
        "channel": "card",
    }
    return {"reference": reference, "access_code": "code", "authorization_url": "https://checkout.paystack.com/" + reference}


class Messages(Handler):
    def do_POST(self):
        body = self.body().decode()
        headers = {k.lower(): v for k, v in self.headers.items() if k.lower().startswith("x-medusa")}
        messages.append({"path": self.path, "headers": headers, "body": body})
        self.answer(200, {})


class Control(Handler):
    def do_GET(self):
        self.answer(200, {"payments": list(payments.values()), "messages": messages, "refunds": refunds})

    def do_POST(self):
        """{"reference", "times"}: the payment succeeds, and Paystack says so that many times at one moment."""
        asked = json.loads(self.body())
        payment = payments[asked["reference"]]
        payment["status"] = "success"
        raw = json.dumps({"event": "charge.success", "data": payment}).encode()
        answers = []
        tellers = [threading.Thread(target=lambda: answers.append(tell_medusa(raw))) for _ in range(asked.get("times", 1))]
        for each in tellers:
            each.start()
        for each in tellers:
            each.join()
        self.answer(200, answers)


def tell_medusa(raw):
    signature = hmac.new(PAYSTACK_KEY.encode(), raw, hashlib.sha512).hexdigest()
    headers = {"content-type": "application/json", "x-paystack-signature": signature}
    try:
        return urllib.request.urlopen(urllib.request.Request(MEDUSA_HOOK, raw, headers)).status
    except urllib.error.HTTPError as e:
        return e.code


def main(gateway):
    for address, handler in ((("127.0.0.1", 9922), Paystack), (("127.0.0.1", 9911), Messages), ((gateway, 9933), Control)):
        threading.Thread(target=ThreadingHTTPServer(address, handler).serve_forever).start()


if __name__ == "__main__":
    main(sys.argv[1])
