from datetime import timedelta

from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import TruncWeek
from django.utils import timezone

from activities.models import LearningActivity
from projects.models import Project
from resources.models import LearningResource
from skills.models import Skill


def get_dashboard_data(user, today=None):
    today = today or timezone.localdate()
    projects = Project.objects.filter(user=user)
    skills = Skill.objects.filter(user=user)
    resources = LearningResource.objects.filter(user=user)
    activities = LearningActivity.objects.filter(user=user, activity_date__lte=today)

    project_stats = projects.aggregate(
        total=Count("id"),
        completed=Count("id", filter=Q(status=Project.Status.COMPLETED)),
        in_progress=Count("id", filter=Q(status=Project.Status.IN_PROGRESS)),
        not_started=Count("id", filter=Q(status=Project.Status.NOT_STARTED)),
        on_hold=Count("id", filter=Q(status=Project.Status.ON_HOLD)),
        average_progress=Avg("progress"),
    )
    skill_stats = skills.aggregate(total=Count("id"))
    resource_stats = resources.aggregate(
        total=Count("id"),
        saved=Count("id", filter=Q(status=LearningResource.Status.SAVED)),
        learning=Count("id", filter=Q(status=LearningResource.Status.LEARNING)),
        completed=Count("id", filter=Q(status=LearningResource.Status.COMPLETED)),
    )

    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    activity_stats = activities.aggregate(
        total=Count("id"),
        total_minutes=Sum("duration_minutes"),
        weekly_minutes=Sum(
            "duration_minutes",
            filter=Q(activity_date__gte=week_start),
        ),
        monthly_minutes=Sum(
            "duration_minutes",
            filter=Q(activity_date__gte=month_start),
        ),
        average_minutes=Avg("duration_minutes"),
    )

    project_status_counts = {
        row["status"]: row["total"]
        for row in projects.values("status").annotate(total=Count("id"))
    }
    skill_category_counts = {
        row["category"]: row["total"]
        for row in skills.values("category").annotate(total=Count("id"))
    }
    skill_proficiency_counts = {
        row["proficiency"]: row["total"]
        for row in skills.values("proficiency").annotate(total=Count("id"))
    }

    history_start = week_start - timedelta(weeks=7)
    weekly_activity = list(
        activities.filter(activity_date__gte=history_start)
        .annotate(week=TruncWeek("activity_date"))
        .values("week")
        .annotate(minutes=Sum("duration_minutes"))
        .order_by("week")
    )

    total_minutes = activity_stats["total_minutes"] or 0
    category_labels = dict(Skill.Category.choices)
    proficiency_labels = dict(Skill.Proficiency.choices)

    return {
        "project_total": project_stats["total"],
        "project_completed": project_stats["completed"],
        "project_in_progress": project_stats["in_progress"],
        "project_not_started": project_stats["not_started"],
        "project_on_hold": project_stats["on_hold"],
        "project_average_progress": round(project_stats["average_progress"] or 0),
        "skill_total": skill_stats["total"],
        "resource_total": resource_stats["total"],
        "resource_saved": resource_stats["saved"],
        "resource_learning": resource_stats["learning"],
        "resource_completed": resource_stats["completed"],
        "activity_total": activity_stats["total"],
        "learning_minutes": total_minutes,
        "learning_hours": round(total_minutes / 60, 1),
        "weekly_learning_minutes": activity_stats["weekly_minutes"] or 0,
        "monthly_learning_minutes": activity_stats["monthly_minutes"] or 0,
        "average_activity_minutes": round(activity_stats["average_minutes"] or 0),
        "recent_projects": projects.order_by("-updated_at")[:5],
        "in_progress_projects": projects.filter(
            status=Project.Status.IN_PROGRESS
        ).order_by("-updated_at")[:5],
        "recent_skills": skills.order_by("-updated_at")[:5],
        "recent_resources": resources.order_by("-date_added")[:5],
        "recent_activities": activities.select_related(
            "related_skill",
            "related_project",
        ).order_by("-activity_date", "-created_at")[:6],
        "skill_categories": [
            {
                "label": category_labels.get(category, category),
                "count": skill_category_counts.get(category, 0),
            }
            for category in category_labels
            if skill_category_counts.get(category, 0)
        ],
        "chart_data": {
            "project_status": {
                "labels": [label for _, label in Project.Status.choices],
                "values": [
                    project_status_counts.get(value, 0)
                    for value, _ in Project.Status.choices
                ],
            },
            "skill_categories": {
                "labels": [
                    category_labels[category]
                    for category in category_labels
                    if skill_category_counts.get(category, 0)
                ],
                "values": [
                    skill_category_counts[category]
                    for category in category_labels
                    if skill_category_counts.get(category, 0)
                ],
            },
            "skill_proficiency": {
                "labels": [label for _, label in Skill.Proficiency.choices],
                "values": [
                    skill_proficiency_counts.get(value, 0)
                    for value, _ in Skill.Proficiency.choices
                ],
            },
            "learning_weeks": {
                "labels": [
                    entry["week"].strftime("%b %d")
                    for entry in weekly_activity
                ],
                "values": [
                    round(entry["minutes"] / 60, 2)
                    for entry in weekly_activity
                ],
            },
        },
    }
