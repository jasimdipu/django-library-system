from celery import shared_task
from .models import Loan
from django.core.mail import send_mail
from django.conf import settings
from django.utils import datetime

BatchSize = 500

@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        send_mail(
            subject='Book Loaned Successfully',
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
    except Loan.DoesNotExist:
        pass



@shared_task(
    bind=True,
    name="library.tasks.check_overdue_loans",
    queue='notifications',
    max_retries=3,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=300,
    retry_jitter=True,
    rate_limit='30/m',
    acks_late=True
)
def check_overdue_loans():
    today = datetime.date.today()
    overdue_loans = (Loan.objects
        .filter(is_returned=False, due_date__lt=today)
        .select_related("book", "member", "member__user")
        .only('id', 'due_date', 'book_title', 'member_id', 'member__user', 'member__user__username', 'member__user__email')
        ).iterator(chunk_size=BatchSize)

    send_count = 0
    error_count = 0


    for loan in overdue_loans:
        try:

            days_overdue = (today - loan.due_date).days
            send_mail(
                subject=f"Overdue reminder {days_overdue}",
                message=(
                    f"Hello {loan.member.user.username} \n\n You book loan have {days_overdue} delays, please return it as soon as posible"
                    ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list = [loan.member.user.email],
                fail_silently=True
                )
            send_count += 1

        except Exception as e:
            error_count += 1
            logger.log(f"Failed to send email reminder")

        logger.info(f"Overdue reminder completed, send:{send_count}, error={error_count}")
        return {
        'status': "completed",
        'sent': send_count
        'error': error_count
        }
