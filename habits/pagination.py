from rest_framework.pagination import PageNumberPagination


class HabitPagination(PageNumberPagination):
    page_size = 5  # По заданию выводим по 5 привычек на страницу
    page_size_query_param = 'page_size'
    max_page_size = 10
