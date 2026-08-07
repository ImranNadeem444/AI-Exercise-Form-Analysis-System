import os
import shutil
from datetime import datetime

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.exercise_session import ExerciseSession
from app.services.ai_service import AIService


class UploadService:

    ALLOWED_EXTENSIONS = {
        ".mp4",
        ".avi",
        ".mov",
        ".mkv",
        ".webm",
    }

    # Exercises analyzed as static holds rather
    # than repetition-based movements.
    STATIC_HOLD_EXERCISES = {
        "plank",
        "planks",
        "neck stretch",
        "neck stretches",
    }

    # =====================================================
    # GET UPLOADS
    # =====================================================

    @staticmethod
    def get_uploads(
        db: Session,
        user_id: int,
    ) -> list[ExerciseSession]:

        return (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id,
                ExerciseSession.video_path.isnot(None),
            )
            .order_by(
                ExerciseSession.created_at.desc()
            )
            .all()
        )

    # =====================================================
    # NORMALIZE EXERCISE NAME
    # =====================================================

    @staticmethod
    def _normalize_exercise_name(
        exercise_session: ExerciseSession,
    ) -> str:

        if not exercise_session.exercise:
            return ""

        name = (
            exercise_session.exercise.name or ""
        )

        name = (
            name
            .lower()
            .replace("-", " ")
            .replace("_", " ")
        )

        return " ".join(
            name.split()
        )

    # =====================================================
    # UPLOAD VIDEO
    # =====================================================

    @staticmethod
    def upload_video(
        db: Session,
        session_id: int,
        user_id: int,
        file: UploadFile,
    ) -> ExerciseSession:

        # -------------------------------------------------
        # 1. Check session
        # -------------------------------------------------

        exercise_session = (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.id == session_id
            )
            .first()
        )

        if not exercise_session:
            raise HTTPException(
                status_code=404,
                detail="Exercise session not found.",
            )

        # -------------------------------------------------
        # 2. Check ownership
        # -------------------------------------------------

        if exercise_session.user_id != user_id:
            raise HTTPException(
                status_code=403,
                detail=(
                    "You are not authorized to "
                    "upload to this session."
                ),
            )

        # -------------------------------------------------
        # 3. Validate file
        # -------------------------------------------------

        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid video filename.",
            )

        extension = os.path.splitext(
            file.filename
        )[1].lower()

        if (
            extension
            not in UploadService.ALLOWED_EXTENSIONS
        ):
            raise HTTPException(
                status_code=400,
                detail="Unsupported video format.",
            )

        # -------------------------------------------------
        # 4. Upload directory
        # -------------------------------------------------

        os.makedirs(
            settings.UPLOAD_DIR,
            exist_ok=True,
        )

        # -------------------------------------------------
        # 5. Unique filename
        # -------------------------------------------------

        filename = (
            f"{session_id}_"
            f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            f"{extension}"
        )

        filepath = os.path.join(
            settings.UPLOAD_DIR,
            filename,
        )

        # -------------------------------------------------
        # 6. Save video
        # -------------------------------------------------

        try:

            with open(
                filepath,
                "wb",
            ) as buffer:

                shutil.copyfileobj(
                    file.file,
                    buffer,
                )

            exercise_session.video_path = (
                filepath
            )

            exercise_session.status = (
                "Completed"
            )

            exercise_session.analysis_status = (
                "Pending"
            )

            if exercise_session.ended_at is None:
                exercise_session.ended_at = (
                    datetime.utcnow()
                )

            db.commit()
            db.refresh(
                exercise_session
            )

        except Exception as exc:

            db.rollback()

            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except OSError:
                    pass

            session_to_clean = (
                db.query(ExerciseSession)
                .filter(
                    ExerciseSession.id
                    == session_id
                )
                .first()
            )

            if session_to_clean:
                db.delete(
                    session_to_clean
                )
                db.commit()

            if isinstance(
                exc,
                HTTPException,
            ):
                raise exc

            raise HTTPException(
                status_code=500,
                detail=(
                    "Video upload failed. "
                    "Please try again."
                ),
            )

        # -------------------------------------------------
        # 7. Run AI
        # -------------------------------------------------

        try:

            print("=" * 60)
            print(
                "Starting AI analysis "
                "from UploadService"
            )
            print("=" * 60)

            exercise_session.analysis_status = (
                "Processing"
            )

            db.commit()
            db.refresh(
                exercise_session
            )

            # -------------------------------------------------
            # Run exercise-specific AI
            # -------------------------------------------------

            result = AIService.run_analysis(
                exercise_session
            )

            if not isinstance(
                result,
                dict,
            ):
                raise ValueError(
                    "AI analysis returned "
                    "an invalid result."
                )

            # -------------------------------------------------
            # 8. Determine exercise type
            # -------------------------------------------------

            exercise_name = (
                UploadService
                ._normalize_exercise_name(
                    exercise_session
                )
            )

            is_static_hold = (
                exercise_name
                in UploadService.STATIC_HOLD_EXERCISES
            )

            print(
                f"Exercise Type : "
                f"{'STATIC HOLD' if is_static_hold else 'REPETITION'}"
            )

            # -------------------------------------------------
            # 9. Overall score
            # -------------------------------------------------

            overall_score = float(
                result.get(
                    "overall_score",
                    0.0,
                )
                or 0.0
            )

            # =================================================
            # STATIC HOLD EXERCISES
            # =================================================

            if is_static_hold:

                print(
                    "Processing static-hold "
                    "AI result..."
                )

                # Static exercises don't use reps.
                total_reps = 0
                correct_reps = 0
                incorrect_reps = 0

                valid_hold_duration = float(
                    result.get(
                        "valid_hold_duration",
                        result.get(
                            "hold_duration",
                            0.0,
                        ),
                    )
                    or 0.0
                )

                video_duration = float(
                    result.get(
                        "video_duration",
                        result.get(
                            "duration",
                            0.0,
                        ),
                    )
                    or 0.0
                )

                form_quality = result.get(
                    "form_quality"
                )

                # ---------------------------------------------
                # Plank-specific values
                # ---------------------------------------------

                average_body_angle = result.get(
                    "average_body_angle"
                )

                average_knee_angle = result.get(
                    "average_knee_angle"
                )

                # ---------------------------------------------
                # Neck Stretch-specific values
                # ---------------------------------------------

                average_tilt = result.get(
                    "average_tilt"
                )

                maximum_tilt = result.get(
                    "maximum_tilt"
                )

                stretch_direction = result.get(
                    "stretch_direction"
                )

                # ---------------------------------------------
                # Build feedback
                # ---------------------------------------------

                feedback_parts = []

                if form_quality:
                    feedback_parts.append(
                        f"Form quality: "
                        f"{form_quality}."
                    )

                feedback_parts.append(
                    f"Valid hold: "
                    f"{valid_hold_duration:.1f} sec."
                )

                if video_duration > 0:
                    feedback_parts.append(
                        f"Video duration: "
                        f"{video_duration:.1f} sec."
                    )

                feedback_parts.append(
                    f"Overall score: "
                    f"{overall_score:.1f}%."
                )

                # ---------------------------------------------
                # Plank feedback
                # ---------------------------------------------

                if average_body_angle is not None:
                    feedback_parts.append(
                        f"Average body angle: "
                        f"{float(average_body_angle):.1f} degrees."
                    )

                if average_knee_angle is not None:
                    feedback_parts.append(
                        f"Average knee angle: "
                        f"{float(average_knee_angle):.1f} degrees."
                    )

                # ---------------------------------------------
                # Neck Stretch feedback
                # ---------------------------------------------

                if average_tilt is not None:
                    feedback_parts.append(
                        f"Average neck tilt: "
                        f"{float(average_tilt):.1f} degrees."
                    )

                if maximum_tilt is not None:
                    feedback_parts.append(
                        f"Maximum neck tilt: "
                        f"{float(maximum_tilt):.1f} degrees."
                    )

                if stretch_direction:
                    feedback_parts.append(
                        f"Stretch side: "
                        f"{stretch_direction}."
                    )

                # ---------------------------------------------
                # Analyzer issues
                # ---------------------------------------------

                static_issues = result.get(
                    "issues",
                    [],
                )

                if static_issues:

                    feedback_parts.append(
                        " ".join(
                            str(issue)
                            for issue
                            in static_issues
                            if issue
                        )
                    )

                feedback = " ".join(
                    feedback_parts
                )

            # =================================================
            # REPETITION EXERCISES
            # =================================================

            else:

                total_reps = int(
                    result.get(
                        "total_reps_counted",
                        0,
                    )
                    or 0
                )

                correct_reps = 0
                incorrect_reps = 0

                reps_data = result.get(
                    "reps",
                    [],
                )

                # ---------------------------------------------
                # Calculate correct / incorrect from reps
                # ---------------------------------------------

                for rep in reps_data:

                    if not rep.get(
                        "counted",
                        False,
                    ):
                        continue

                    rep_score = float(
                        rep.get(
                            "score",
                            0.0,
                        )
                        or 0.0
                    )

                    if rep_score >= 70:
                        correct_reps += 1

                    else:
                        incorrect_reps += 1

                # ---------------------------------------------
                # Analyzer may provide counts directly
                # ---------------------------------------------

                if not reps_data:

                    correct_reps = int(
                        result.get(
                            "correct_reps",
                            correct_reps,
                        )
                        or 0
                    )

                    incorrect_reps = int(
                        result.get(
                            "incorrect_reps",
                            incorrect_reps,
                        )
                        or 0
                    )

                # ---------------------------------------------
                # Build feedback
                # ---------------------------------------------

                issues = []

                ignored_partial_reps = 0

                for rep in reps_data:

                    if not rep.get(
                        "counted",
                        False,
                    ):

                        if rep.get(
                            "is_edge_case",
                            False,
                        ):
                            ignored_partial_reps += 1

                        continue

                    rep_issues = rep.get(
                        "issues",
                        [],
                    )

                    issues.extend(
                        rep_issues
                    )

                # Include top-level analyzer issues.
                issues.extend(
                    result.get(
                        "issues",
                        [],
                    )
                )

                unique_issues = list(
                    dict.fromkeys(
                        str(issue)
                        for issue in issues
                        if issue
                    )
                )

                if unique_issues:

                    feedback = " | ".join(
                        unique_issues
                    )

                elif total_reps > 0:

                    feedback = (
                        f"Good exercise form. "
                        f"{total_reps} complete "
                        f"{'repetition was' if total_reps == 1 else 'repetitions were'} "
                        f"analyzed with an overall "
                        f"score of "
                        f"{overall_score:.1f}%."
                    )

                else:

                    feedback = (
                        "No complete repetitions "
                        "were detected."
                    )

                if ignored_partial_reps > 0:

                    feedback += (
                        f" {ignored_partial_reps} "
                        f"incomplete "
                        f"{'movement was' if ignored_partial_reps == 1 else 'movements were'} "
                        f"ignored."
                    )

            # -------------------------------------------------
            # Keep feedback inside DB String(1000)
            # -------------------------------------------------

            feedback = feedback[:1000]

            # -------------------------------------------------
            # 10. Save AI result
            # -------------------------------------------------

            exercise_session.total_reps = (
                total_reps
            )

            exercise_session.correct_reps = (
                correct_reps
            )

            exercise_session.incorrect_reps = (
                incorrect_reps
            )

            exercise_session.score = (
                overall_score
            )

            exercise_session.feedback = (
                feedback
            )

            exercise_session.analysis_status = (
                "Completed"
            )

            exercise_session.analyzed_at = (
                datetime.utcnow()
            )

            db.commit()

            db.refresh(
                exercise_session
            )

            # -------------------------------------------------
            # Terminal output
            # -------------------------------------------------

            print("=" * 60)

            print(
                "AI result saved to database"
            )

            print("=" * 60)

            print(
                f"Session ID     : "
                f"{exercise_session.id}"
            )

            print(
                f"Exercise       : "
                f"{exercise_session.exercise.name}"
            )

            print(
                f"Total Reps     : "
                f"{exercise_session.total_reps}"
            )

            print(
                f"Correct Reps   : "
                f"{exercise_session.correct_reps}"
            )

            print(
                f"Incorrect Reps : "
                f"{exercise_session.incorrect_reps}"
            )

            print(
                f"Score          : "
                f"{exercise_session.score}"
            )

            print(
                f"Feedback       : "
                f"{exercise_session.feedback}"
            )

            print(
                f"Analysis Status: "
                f"{exercise_session.analysis_status}"
            )

        # -------------------------------------------------
        # 11. AI failure
        # -------------------------------------------------

        except Exception as exc:

            db.rollback()

            print(
                f"AI analysis failed: {exc}"
            )

            exercise_session = (
                db.query(ExerciseSession)
                .filter(
                    ExerciseSession.id
                    == session_id
                )
                .first()
            )

            if exercise_session:

                exercise_session.analysis_status = (
                    "Failed"
                )

                exercise_session.feedback = (
                    f"AI analysis failed: "
                    f"{str(exc)}"
                )[:1000]

                exercise_session.analyzed_at = None

                db.commit()

                db.refresh(
                    exercise_session
                )

        return exercise_session

    # =====================================================
    # DELETE UPLOAD
    # =====================================================

    @staticmethod
    def delete_upload(
        db: Session,
        session_id: int,
        user_id: int,
    ):

        exercise_session = (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.id == session_id,
                ExerciseSession.user_id == user_id,
            )
            .first()
        )

        if not exercise_session:
            raise HTTPException(
                status_code=404,
                detail="Upload not found.",
            )

        # -------------------------------------------------
        # Delete physical video
        # -------------------------------------------------

        if (
            exercise_session.video_path
            and os.path.exists(
                exercise_session.video_path
            )
        ):
            os.remove(
                exercise_session.video_path
            )

        # -------------------------------------------------
        # Reset upload / AI fields
        # -------------------------------------------------

        exercise_session.video_path = None

        exercise_session.analysis_status = (
            "Pending"
        )

        exercise_session.feedback = None

        exercise_session.analyzed_at = None

        exercise_session.total_reps = 0

        exercise_session.correct_reps = 0

        exercise_session.incorrect_reps = 0

        exercise_session.score = 0.0

        db.commit()

        db.refresh(
            exercise_session
        )

        return {
            "message": (
                "Upload deleted successfully."
            )
        }