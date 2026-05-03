import asyncio
from .milvus_extractor import search_milvus
from langchain.prompts import PromptTemplate
from langchain_ollama import OllamaLLM

_llm = None

def initialize_llm():
    global _llm
    if _llm is None:
        _llm = OllamaLLM(
            model='llama3.2:3b',
            base_url="http://ollama:11434"
        )
    return _llm


async def generate_content(query, pages):
    max_tokens= 128000
    words_per_page = 250
    total_word_count = pages * words_per_page
    abstract_page = .5
    citation_page = .5
    body_page = pages - abstract_page - citation_page
    abstract_word_count = words_per_page * abstract_page
    citation_word_count = words_per_page * citation_page
    body_word_count = words_per_page * body_page
    total_allocated_words = abstract_word_count + citation_word_count + body_word_count
    if total_allocated_words != total_word_count:
        body_word_count += total_word_count - total_allocated_words
    
    #each four letter word is counted as token 
    def token_count(text):
        words = text.split()
        return int(len(words) * 1.5)
    def count_words(text):
        return len(text.split())
    
    llm = initialize_llm()
    from_milvus = search_milvus(query)

    relevant_content = []
    metadata_list = []

    for results in from_milvus:
        relevant_content.append(results['text'])
        if results.get('meta_data'):
            metadata_list.append(results['meta_data'])

    content_as_string = '\n'.join(relevant_content)

    metadata_string = ""
    for meta in metadata_list:
        for key, value in meta.items():
            metadata_string += f"{key.capitalize()}: {value}\n"

    yield f"Found {len(relevant_content)} relevant text segments...\n"
    await asyncio.sleep(0)  #Prevent blocking

    total_tokens = token_count(content_as_string)
    if total_tokens <= max_tokens:
        content_chunks = [content_as_string] #doesnt exceed max tokens so just use the content as is
    #total tokens exceed max tokens so we need to split the content into chunks to account for context window
    else:
        words = content_as_string.split() #list of relevant content words
        content_chunks = [] #main list of content chunks
        current_chunk = [] #current chunk of content
        current_chunk_tokens = 0 #current chunk token count
        for word in words:
            word_tokens = token_count(word) + 1  #need to add one for a space after each word
            if current_chunk_tokens + word_tokens <= max_tokens: #if adding the word to the current chunk doesnt exceed the max tokens
                current_chunk.append(word) #add the word to the current chunk
                current_chunk_tokens += word_tokens #increment the current chunk token count
            else:  
                content_chunks.append(' '.join(current_chunk)) #add the current chunk to the main list of content chunks 
                current_chunk = [word] #start a new chunk with the current word
                current_chunk_tokens = word_tokens #set the current chunk token count to the token count of the current word
        #add last chunk to the main list of content chunks
        if current_chunk:
            content_chunks.append(' '.join(current_chunk))
                
    body_template = PromptTemplate(
        input_variables=["query", "relevant_content", "target_word_count"],
        template="Generate the main body text of a research paper on {query}, excluding introductions, headings, or abstracts. Synthesize an in depth discussion by paraphrasing and integrating the following extracted content from an attached paper: {relevant_content}. Create a cohesive narrative that seamlessly weaves together the methodology, results, and implications of the research, ensuring a formal academic tone throughout. Structure the text logically with clear transitions between ideas, avoiding distinct section break. The body should be approximately {target_word_count} words, with the final 10-15% dedicated to a conclusion summarizing.Avoid redundancy. DO NOT INLCUDE EXTRA THINGS SUCH AS RECOMMENDATIONS FOR THE USER, ONLY GENERATE THE BODY AND CONCLUSION."
    )
    expand_template = PromptTemplate(
        input_variables=["body_text", "additional_words", "query"],
        template="The following body text is {additional_words} words short of the target word count. Expand the content by approximately {additional_words} words while maintaining the same formal academic style, topic, and logical flow. Enhance the text by elaborating on existing ideas, providing additional ideas, or discussing implications or limitations relevant to the BODY, RELEVANT CONTENT AND QUERY. Avoid introducing repeating existing content unnecessarily. Ensure factual consistency with the original text AND QUERY : {body_text}, {query}."
    )
    abstract_template = PromptTemplate(
        input_variables=["query", "relevant_content", "body_text", "target_word_count"],
        template="Generate the abstract text for a research paper on {query}, excluding headings or introductory phrases. The abstract should be a CONCISE summary using the provided main body text and integrate key insights from the following extracted content: {relevant_content} with a main focus on how it will answer the user's {query}. Follow a standard academic abstract structure.Use a formal academic tone and avoid redundancy between the body text and extracted content. The abstract should be about {target_word_count} words, do not go way over this word count. Main body text: {body_text}. DO NOT TALK ABOUT ANYTHING OTHER THAN THE ABSTRACT. DO NOT TELL THE USER HOW LONG IT IS BEFORE GENERATING"
    )

    #Generating Content
    yield "LLM started generating body text...\n"
    await asyncio.sleep(0)  

    #Generate body text without streaming
    body_text = []
    for chunk in content_chunks:
        body_prompt = body_template.format(query=query, relevant_content=chunk, target_word_count=body_word_count)
        generated_text = ""
        async for text_chunk in llm.astream(body_prompt):
            generated_text += text_chunk
            await asyncio.sleep(0)
        body_text.append(generated_text)

    combined_body_text = '\n'.join(body_text)
    
    #expanding content if it is less than 90% of the target word count
    actual_body_word_count = count_words(combined_body_text)
    if actual_body_word_count < body_word_count * 0.9:
        additional_word_amount = body_word_count - actual_body_word_count
        expand_prompt = expand_template.format(body_text=combined_body_text, additional_words=additional_word_amount)
        
        yield "\nExpanding body text to meet word count...\n"
        await asyncio.sleep(0)
        
        expanded_text = ""
        async for text_chunk in llm.astream(expand_prompt):
            expanded_text += text_chunk
            await asyncio.sleep(0)
        
        combined_body_text = expanded_text

    #Generate and stream abstract
    yield "\nGenerating abstract...\n"
    await asyncio.sleep(0)

    abstract_prompt = abstract_template.format(
        query=query, 
        relevant_content=content_as_string, 
        body_text=combined_body_text,
        target_word_count=abstract_word_count
    )

    yield "Abstract:\n"
    async for text_chunk in llm.astream(abstract_prompt):
        yield text_chunk
        await asyncio.sleep(0)
    yield "\n"

    #Stream body text
    yield "\nBody:\n"
    #Extract body without conclusion (if conclusion is explicitly marked)
    conclusion_marker = "**Conclusion**"
    body_without_conclusion = combined_body_text
    conclusion_text = ""
    if conclusion_marker in combined_body_text:
        parts = combined_body_text.split(conclusion_marker)
        body_without_conclusion = parts[0].strip()
        conclusion_text = conclusion_marker + parts[1].strip() if len(parts) > 1 else ""
    else:
        #If no explicit conclusion marker, take the last 15% of the body as conclusion
        words = combined_body_text.split()
        conclusion_word_count = int(len(words) * 0.15)
        body_word_count = len(words) - conclusion_word_count
        body_without_conclusion = ' '.join(words[:body_word_count]).strip()
        conclusion_text = ' '.join(words[body_word_count:]).strip()
    
    yield body_without_conclusion + "\n"
    await asyncio.sleep(0)

    # Stream conclusion
    if conclusion_text:
        yield conclusion_text + "\n"
        await asyncio.sleep(0)

    # Generate and stream citations
    yield "\n Citations...\n"
    await asyncio.sleep(0)

    def generate_apa_citation(metadata):
        
        citation_parts = []
        
        #if metadata has any valid fields
        has_metadata = False
        if metadata.get('author') or metadata.get('title') or metadata.get('filename'):
            has_metadata = True
        
        if not has_metadata:
            #if no other metadata return filename so user can know that the file was used
            filename = metadata.get('filename', 'filename')
            return f"Retrieved from {filename}. No other metadata found."
        

        author = metadata.get('author')
        if author:
            #multiple authors
            authors = author.split(',')
            author_list = []
            for a in authors:
                trimmed_author = a.strip()
                if trimmed_author:
                    author_list.append(trimmed_author)
            if len(author_list) > 1:
                author_str = ''
                for i in range(len(author_list) - 1):
                    author_str += author_list[i] + ', '
                author_str += '& ' + author_list[-1]
            else:
                author_str = author_list[0] if author_list else author
            citation_parts.append(author_str)

        #title
        title = metadata.get('title')
        if title:
            #capitalize first letter of title
            title = title[0].upper() + title[1:] if title else title
            citation_parts.append(title)

        #filename
        filename = metadata.get('filename', 'filename')
        citation_parts.append(f"Retrieved from {filename}")

        #join parts with periods and spaces
        citation = ''
        first = True
        for part in citation_parts:
            if not first:
                citation += '. '
            citation += part
            first = False
        if citation and not citation.endswith('.'):
            citation += '.'
        
        return citation
    
    citations = []
    for meta in metadata_list:
        citation = generate_apa_citation(meta)
        citations.append(citation)

    #remove duplicates while preserving order
    seen = set()
    unique_citations = []
    for citation in citations:
        if citation not in seen:
            seen.add(citation)
            unique_citations.append(citation)
    #if no citations, provide a fallback message
    if not unique_citations:
        #use the first filename from metadata_list if available otherwise default
        fallback_filename = 'unknown_file'
        if metadata_list:
            if 'filename' in metadata_list[0]:
                fallback_filename = metadata_list[0]['filename']
        unique_citations = [f"Retrieved from {fallback_filename}. No other metadata found."]

    citation_output = "\n".join(unique_citations)

    yield "citations:\n"
    yield citation_output + "\n"
    await asyncio.sleep(0)

    yield "\nReport generation complete!\n"
    await asyncio.sleep(0)