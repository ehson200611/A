from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Quiz, Question, Choice, StudentAnswer
from .serializers import QuizSerializer, QuestionSerializer, ChoiceSerializer, StudentAnswerSerializer

class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        quiz = self.get_object()
        student = request.user
        answers = request.data.get("answers", [])  # [{"question":1,"choice":3}, ...]

        score = 0
        total = quiz.questions.count()

        for item in answers:
            q_id = item.get("question")
            c_id = item.get("choice")
            try:
                question = Question.objects.get(id=q_id, quiz=quiz)
                choice = Choice.objects.get(id=c_id, question=question)
                StudentAnswer.objects.create(student=student, question=question, selected_choice=choice)
                if choice.is_correct:
                    score += 1
            except:
                continue

        return Response({
            "quiz": quiz.title,
            "score": score,
            "total": total,
            "percentage": (score/total)*100 if total>0 else 0
        })

class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer

class ChoiceViewSet(viewsets.ModelViewSet):
    queryset = Choice.objects.all()
    serializer_class = ChoiceSerializer

class StudentAnswerViewSet(viewsets.ModelViewSet):
    queryset = StudentAnswer.objects.all()
    serializer_class = StudentAnswerSerializer
