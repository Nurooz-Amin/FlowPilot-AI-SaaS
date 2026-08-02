import re
from collections import Counter

from django.conf import settings
from django.db.models import Sum
from django.utils import timezone

from apps.crm.models import Customer, Lead
from apps.documents.models import Document
from apps.support.models import Ticket
from apps.work.models import Task

STOP_WORDS = {
    'the','a','an','and','or','to','of','in','for','is','are','on','with','our','my','me',
    'about','what','how','can','could','please','tell','show','give','this','that','from','your',
}


def _money(value):
    return f"${float(value or 0):,.2f}"


def _pretty(value):
    return str(value or '').replace('_', ' ').title()


def retrieve_context(company, question, limit=5):
    terms = [t for t in re.findall(r'[a-zA-Z0-9]+', question.lower()) if len(t) > 2 and t not in STOP_WORDS]
    docs = Document.objects.filter(company=company, status=Document.Status.READY).exclude(extracted_text='')
    scored = []
    for doc in docs[:100]:
        text = doc.extracted_text.lower()
        score = sum(text.count(term) for term in terms)
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda item: item[0], reverse=True)

    sources, snippets = [], []
    for score, doc in scored[:limit]:
        lower = doc.extracted_text.lower()
        positions = [lower.find(term) for term in terms if lower.find(term) >= 0]
        start = max(0, (min(positions) if positions else 0) - 260)
        snippet = doc.extracted_text[start:start + 1400].strip()
        sources.append({'document_id': str(doc.id), 'title': doc.title, 'score': score})
        snippets.append(f'Document: {doc.title}\n{snippet}')

    leads = Lead.objects.filter(company=company)
    tasks = Task.objects.filter(company=company).select_related('assigned_to')
    tickets = Ticket.objects.filter(company=company).select_related('customer', 'assigned_to')
    customers = Customer.objects.filter(company=company)

    metrics = {
        'customers': customers.count(),
        'leads': leads.count(),
        'active_leads': leads.exclude(status__in=['WON','LOST']).count(),
        'pipeline_value': float(leads.exclude(status='LOST').aggregate(total=Sum('estimated_value'))['total'] or 0),
        'open_tasks': tasks.exclude(status='DONE').count(),
        'overdue_tasks': tasks.filter(due_date__lt=timezone.now()).exclude(status='DONE').count(),
        'open_tickets': tickets.exclude(status='CLOSED').count(),
        'documents': docs.count(),
    }
    snapshot = {
        'metrics': metrics,
        'urgent_tasks': list(tasks.exclude(status='DONE').order_by('-priority', 'due_date').values(
            'title','status','priority','progress','due_date','assigned_to__first_name','assigned_to__last_name'
        )[:8]),
        'top_leads': list(leads.exclude(status='LOST').order_by('-estimated_value').values(
            'name','organization','status','estimated_value','probability'
        )[:8]),
        'open_ticket_details': list(tickets.exclude(status='CLOSED').order_by('-priority','-created_at').values(
            'subject','status','priority','customer__name','assigned_to__first_name','assigned_to__last_name'
        )[:8]),
        'lead_statuses': dict(Counter(leads.values_list('status', flat=True))),
        'task_statuses': dict(Counter(tasks.values_list('status', flat=True))),
        'document_titles': list(docs.values_list('title', flat=True)[:20]),
    }
    context = (
        f'Company metrics: {metrics}\n'
        f'Operational snapshot: {snapshot}\n\n'
        + '\n\n'.join(snippets)
    )
    return context, sources, snapshot


def local_business_answer(question, snapshot, sources):
    q = question.lower()
    m = snapshot['metrics']
    urgent = snapshot['urgent_tasks']
    leads = snapshot['top_leads']
    tickets = snapshot['open_ticket_details']

    if any(word in q for word in ['task', 'workload', 'overdue', 'priority', 'attention']):
        lines = [
            '## Task overview',
            f"You currently have **{m['open_tasks']} open tasks**, including **{m['overdue_tasks']} overdue**.",
        ]
        if urgent:
            lines.append('\n### Highest-priority work')
            for task in urgent[:5]:
                assignee = ' '.join(filter(None, [task['assigned_to__first_name'], task['assigned_to__last_name']])) or 'Unassigned'
                due = task['due_date'].strftime('%d %b %Y') if task['due_date'] else 'No due date'
                lines.append(f"- **{task['title']}** — {_pretty(task['priority'])}, {_pretty(task['status'])}, {task['progress']}% complete, {assignee}, due {due}")
            lines.append('\n**Recommended next step:** resolve overdue and urgent items first, then move blocked work to a manager review.')
        else:
            lines.append('There are no open task records to analyze yet.')
        return '\n'.join(lines)

    if any(word in q for word in ['lead', 'pipeline', 'sales', 'opportunity', 'conversion']):
        lines = [
            '## Pipeline overview',
            f"There are **{m['active_leads']} active leads** with an estimated pipeline of **{_money(m['pipeline_value'])}**.",
        ]
        if leads:
            lines.append('\n### Top opportunities')
            for lead in leads[:5]:
                org = lead['organization'] or 'No organization'
                lines.append(f"- **{lead['name']} / {org}** — {_pretty(lead['status'])}, {_money(lead['estimated_value'])}, {lead['probability']}% probability")
            lines.append('\n**Recommended next step:** prioritize high-value qualified leads and assign a dated follow-up to every contacted lead.')
        return '\n'.join(lines)

    if any(word in q for word in ['ticket', 'support', 'customer issue', 'complaint']):
        lines = ['## Support overview', f"There are **{m['open_tickets']} open support tickets**."]
        if tickets:
            lines.append('\n### Tickets requiring attention')
            for ticket in tickets[:5]:
                customer = ticket['customer__name'] or 'No customer linked'
                assignee = ' '.join(filter(None, [ticket['assigned_to__first_name'], ticket['assigned_to__last_name']])) or 'Unassigned'
                lines.append(f"- **{ticket['subject']}** — {_pretty(ticket['priority'])}, {_pretty(ticket['status'])}, {customer}, {assignee}")
            lines.append('\n**Recommended next step:** assign every urgent ticket and set a clear owner before closing resolved cases.')
        return '\n'.join(lines)

    if any(word in q for word in ['document', 'policy', 'knowledge', 'onboarding', 'file']):
        lines = ['## Document knowledge']
        if sources:
            lines.append(f"I found relevant material in **{len(sources)} processed document(s)**:")
            for source in sources:
                lines.append(f"- **{source['title']}**")
            lines.append('\nThe answer should be based on those retrieved passages. Connect OpenAI or Gemini for a fuller natural-language synthesis.')
        elif snapshot['document_titles']:
            lines.append(f"Your workspace has **{m['documents']} AI-ready documents**, but none closely matched this question.")
            lines.append('Available documents: ' + ', '.join(snapshot['document_titles'][:8]))
        else:
            lines.append('No processed documents are available yet. Upload a PDF, TXT, MD, CSV or JSON file and wait for the status to become **Ready**.')
        return '\n'.join(lines)

    return '\n'.join([
        '## Business health summary',
        f"- **Customers:** {m['customers']}",
        f"- **Active leads:** {m['active_leads']} with {_money(m['pipeline_value'])} in pipeline",
        f"- **Open tasks:** {m['open_tasks']} ({m['overdue_tasks']} overdue)",
        f"- **Open tickets:** {m['open_tickets']}",
        f"- **AI-ready documents:** {m['documents']}",
        '',
        '**Suggested focus:** clear overdue work, follow up on the highest-value active leads, and make sure urgent support tickets have an owner.',
        '',
        'You can ask follow-up questions such as “Which task is most urgent?”, “Show my top leads”, or “Summarize our onboarding document.”',
    ])


def generate_answer(company, question, history=None):
    context, sources, snapshot = retrieve_context(company, question)
    instructions = (
        'You are FlowPilot AI, a practical business operations copilot. '
        'Respond naturally like a high-quality conversational assistant. Use Markdown with short headings or bullets when useful. '
        'Use only the supplied company context for company-specific facts. Never invent records and never mix data between companies. '
        'When information is missing, state that clearly. Give specific, actionable recommendations and answer follow-up questions using conversation history.\n\n'
        + context
    )
    provider = settings.AI_PROVIDER

    if provider == 'openai' and settings.OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            input_messages = (history or [])[-12:] + [{'role': 'user', 'content': question}]
            if hasattr(client, 'responses'):
                response = client.responses.create(
                    model=settings.OPENAI_MODEL,
                    instructions=instructions,
                    input=input_messages,
                    max_output_tokens=1200,
                    store=False,
                )
                return response.output_text.strip(), sources, 'openai'
            messages = [{'role': 'system', 'content': instructions}] + input_messages
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=0.25,
                max_tokens=1200,
            )
            return response.choices[0].message.content.strip(), sources, 'openai'
        except Exception as exc:
            answer = local_business_answer(question, snapshot, sources)
            answer += f"\n\n> OpenAI could not be reached, so FlowPilot used its local business analysis instead. Check the API configuration. ({type(exc).__name__})"
            return answer, sources, 'local-fallback'

    if provider == 'gemini' and settings.GEMINI_API_KEY:
        try:
            from google import genai
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            history_text = '\n'.join(f"{item['role']}: {item['content']}" for item in (history or [])[-12:])
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=f'{instructions}\n\nConversation:\n{history_text}\n\nUser: {question}',
            )
            return response.text.strip(), sources, 'gemini'
        except Exception as exc:
            answer = local_business_answer(question, snapshot, sources)
            answer += f"\n\n> Gemini could not be reached, so FlowPilot used its local business analysis instead. Check the API configuration. ({type(exc).__name__})"
            return answer, sources, 'local-fallback'

    contextual_question = question
    if history and len(question.split()) <= 5:
        previous_user = next((item['content'] for item in reversed(history) if item.get('role') == 'user'), '')
        contextual_question = f'{previous_user} {question}'.strip()
    return local_business_answer(contextual_question, snapshot, sources), sources, 'local'
