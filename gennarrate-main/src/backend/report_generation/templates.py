TEMPLATES = {
    "default": """
    **Title:** {title}

    **Introduction:**  
    {introduction}

    **Abstract:**  
    {abstract}

    **Body:**  
    {body}

    **Conclusion:**  
    {conclusion}

    **Citations:**  
    {citations}
    """.strip(),
}

def get_template(template_name="default"):
    template = TEMPLATES.get(template_name, TEMPLATES["default"])

    # Provide default empty values for missing placeholders to prevent KeyError
    return template.format(
        title="N/A",
        introduction="N/A",
        abstract="N/A",
        body="N/A",
        conclusion="N/A",
        citations="N/A"
    )