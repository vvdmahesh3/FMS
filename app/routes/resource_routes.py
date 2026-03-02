from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from app import db
from app.models.resource import Resource
from app.utils.access_control import require_role
from app.utils.role_context import get_role_context


resource_bp = Blueprint("resource", __name__)


@resource_bp.route("/faculty/resources", methods=["GET", "POST"])
@require_role("faculty", permission="docuvault")
def faculty_resources():
    """DocVault / ResourceZone – faculty side to add resources for their class."""

    context = get_role_context()
    faculty = context["user"]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "other").strip() or "other"
        url_val = request.form.get("url", "").strip() or None
        description = request.form.get("description", "").strip() or None

        if not title:
            flash("Title is required.", "error")
            return redirect(url_for("resource.faculty_resources"))

        res = Resource(
            branch=faculty.department,
            section=faculty.section,
            title=title,
            category=category,
            url=url_val,
            description=description,
            created_by_faculty_id=faculty.faculty_id,
        )
        db.session.add(res)
        db.session.commit()

        flash("Resource added to DocVault.", "success")
        return redirect(url_for("resource.faculty_resources"))

    resources = (
        Resource.query.filter_by(
            branch=faculty.department,
            section=faculty.section,
        )
        .order_by(Resource.created_at.desc())
        .all()
    )

    return render_template(
        "resource/faculty_resources.html",
        user=faculty,
        resources=resources,
    )


@resource_bp.route("/student/resources", methods=["GET"])
@require_role("student", permission="docuvault")
def student_resources():
    """DocVault – student side to view resources shared for their class."""

    context = get_role_context()
    student = context["user"]

    resources = (
        Resource.query.filter_by(
            branch=student.branch,
            section=student.section,
        )
        .order_by(Resource.created_at.desc())
        .all()
    )

    return render_template(
        "resource/student_resources.html",
        user=student,
        resources=resources,
    )

