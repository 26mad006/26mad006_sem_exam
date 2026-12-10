
import pendulum
from airflow.sdk import dag, task
from airflow.utils.trigger_rule import TriggerRule

@dag(
    dag_id="fitness_alert_system",
    schedule="0 8 * * 1",
    start_date=pendulum.datetime(2026, 12, 7, tz="Asia/Kolkata"),
    catchup=False
)
def fitness_alert_system():

    @task
    def get_member_data():
        return {"name": "Neel", "total_visits": 6}

    @task.branch
    def check_activity(info):
        if info["total_visits"] < 8:
            return "send_alert"
        else:
            return "send_appreciation"

    @task.bash
    def send_alert():
        return 'echo "Please increase your gym visits!"'

    @task.bash
    def send_appreciation():
        return 'echo "Great job! Keep it up!"'

    @task(trigger_rule=TriggerRule.NONE_FAILED_MIN_ONE_SUCCESS)
    def refresh_report():
        print("Fitness report refreshed successfully.")

    member = get_member_data()
    decision = check_activity(member)

    alert = send_alert()
    appreciation = send_appreciation()
    report = refresh_report()

    decision >> [alert, appreciation]
    [alert, appreciation] >> report


fitness_alert_system()
