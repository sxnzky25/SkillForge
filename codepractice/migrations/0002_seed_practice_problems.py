from django.db import migrations


def add_practice_problems(apps, schema_editor):
    PracticeProblem = apps.get_model("codepractice", "PracticeProblem")
    problems = [
        {
            "title": "Print a greeting",
            "language": "python",
            "instructions": (
                "Write the exact Python statement that prints the text "
                "\"Hello, SkillForge!\". Enter the expected source code; "
                "it will be compared as text and will not be executed."
            ),
            "starter_code": "# Write your print statement here",
            "expected_answer": 'print("Hello, SkillForge!")',
        },
        {
            "title": "Log a greeting",
            "language": "javascript",
            "instructions": (
                "Write the exact JavaScript statement that logs the text "
                "\"Hello, SkillForge!\". Enter the expected source code; "
                "it will be compared as text and will not be executed."
            ),
            "starter_code": "// Write your console.log statement here",
            "expected_answer": 'console.log("Hello, SkillForge!");',
        },
        {
            "title": "Print a greeting",
            "language": "cpp",
            "instructions": (
                "Write a C++ main function that prints the text "
                "\"Hello, SkillForge!\". Enter the expected source code; "
                "it will be compared as text and will not be compiled or executed."
            ),
            "starter_code": "// Write your C++ answer here",
            "expected_answer": (
                "#include <iostream>\n\n"
                "int main() {\n"
                '    std::cout << "Hello, SkillForge!" << std::endl;\n'
                "    return 0;\n"
                "}"
            ),
        },
    ]
    for problem in problems:
        PracticeProblem.objects.get_or_create(
            title=problem["title"],
            language=problem["language"],
            defaults={
                "instructions": problem["instructions"],
                "starter_code": problem["starter_code"],
                "expected_answer": problem["expected_answer"],
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("codepractice", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(add_practice_problems, migrations.RunPython.noop),
    ]
