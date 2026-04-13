from locust import HttpUser, between, task


class AppUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task(3)
    def home(self):
        self.client.get("/")

    @task(7)
    def cpu_load(self):
        self.client.get("/work?loops=300000")
