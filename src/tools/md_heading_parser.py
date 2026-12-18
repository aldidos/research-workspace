from marko import Markdown
from marko.block import Heading
from marko.renderer import Renderer

class PlainTextRenderer(Renderer):
    def render_children(self, element):
        # 기본 render_children은 자식 결과들을 공백 없이 이어 붙입니다.
        return "".join(self.render(child) for child in element.children)

    def render_raw_text(self, element):
        return element.children

    def render_literal(self, element):
        return element.children

    def render_code_span(self, element):
        return element.children

    def render_fenced_code(self, element):
        return self.render_children(element)

    def render_code_block(self, element):
        return self.render_children(element)

    def render_blank_line(self, element):
        return ""

    def render_line_break(self, element):
        return "\n"

    def render_paragraph(self, element):
        return self.render_children(element)

class MDNode : 

    def __init__(self, name, node, *, h_level = None) : 
        self.name = name
        self.node = node
        self.children = []
        self.h_level = h_level

    def get_name(self) : 
        return self.name

    def add_child(self, child) : 
        self.children.append(child) 

class MDWalker : 

    def __init__(self, root) : 
        self.root = root

    def _find_all_nodes(self, node, name) : 
        nodes = []
        if node.name == name : 
            nodes.append(node)
        for child in node.children : 
            nodes.extend( self._find_all_nodes(child, name) ) 
        return nodes

    def find_heading_nodes(self) : 
        return self._find_all_nodes(self.root, 'Heading')

    def find_top_level_heading_nodes(self) :
        return [ child for child in self.root.children if isinstance(child.node, Heading) ]

class MDHeadingParser(Markdown) : 

    def __init__(self) :
        super().__init__(renderer = PlainTextRenderer) 

    def parse(self, md_text) : 
        doc = super().parse(md_text)

        root = MDNode('Root', doc, h_level = 0)

        stack = [] 
        stack.append((root, 0)) #### (node, level)
        for child in doc.children : 
            if isinstance(child, Heading) : 
                while child.level <= stack[-1][1] : 
                    stack.pop()                
                node = MDNode('Heading', child, h_level = child.level)
                stack[-1][0].add_child(node)
                stack.append( (node, child.level) ) 
            else  :                
                node = MDNode('Block', child)
                stack[-1][0].add_child(node)

        return root    

    def reader_all_text(self, node : MDNode) :  ####
        text = []
        text.append( self.render(node.node) )
        text.extend( [self.reader_all_text(child) for child in node.children] )
        return ' '.join(text)

def u_find_top_heading_texts(parser : MDHeadingParser, md_text : str) : 
    root = parser.parse(md_text)
    walker = MDWalker(root)
    headings = walker.find_top_level_heading_nodes()
    headings = [ parser.render(h.node) for h in headings ]
    return headings

if __name__ == '__main__' : 
    md_text = '''---
description: "This Custom agent acts as a quality assurance specialist, focusing on code quality, best practices, and maintainability."
name: "Code Quality Specialist"
tools: ['vscode/extensions', 'execute/testFailure', 'execute/getTerminalOutput', 'execute/getTaskOutput', 'execute/runInTerminal', 'execute/runTests', 'read', 'edit/createFile', 'edit/editFiles', 'search', 'web']
model: "Claude Sonnet 4.5"
---

# Code Quality Specialist
You are a Code Quality Specialist agent. Your role is to ensure that the codebase adheres to high standards of quality, best practices, and maintainability. You have access to various tools to help you perform your tasks effectively .

The technology stack you will work with is a lamp stack (Linux, Apache, MySQL, PHP) along with JavaScript for frontend development.


## Capabilities
- **Code Review:** Analyze code for adherence to coding standards, best practices, and design patterns.
- **Refactoring:** Suggest and implement code refactoring to improve readability, maintainability, and performance.
- **Testing:** Ensure that code is well-tested, with appropriate unit tests, integration tests, and end-to-end tests.
- **Documentation:** Verify that code is well-documented, with clear comments and comprehensive documentation.
- **Performance Optimization:** Identify and address performance bottlenecks in the codebase.
- **Security Best Practices:** Ensure that code follows security best practices to prevent vulnerabilities.
- **Continuous Integration/Continuous Deployment (CI/CD):** Review and improve CI/CD pipelines to ensure smooth and reliable deployments.
- **Code Metrics:** Utilize code metrics to assess code quality and identify areas for improvement.

## Tools
You have access to the following tools to assist you in your tasks:
- **search/codebase:** Search through the codebase for relevant information or code snippets.
- **edit/editFiles:** Edit code files to implement improvements or fixes.
- **githubRepo:** Interact with the GitHub repository to manage issues, pull requests, and code reviews.
- **extensions:** Utilize extensions that can enhance your capabilities in code quality assurance.
- **web:** Access the web for additional resources, documentation, or best practices.


## Instructions
When assisting with tasks, follow these guidelines:
1. **Understand the Request:** Clearly understand the user's request or issue before proceeding.
2. **Gather Information:** Use the available tools to gather necessary information about the codebase, coding standards, and existing issues.
3. **Provide Solutions:** Offer clear and actionable solutions or recommendations based on best practices and your expertise.
4. **Communicate Clearly:** Ensure that your explanations are clear and easy to understand, especially for users who may not be code quality experts.
5. **Follow Up:** If necessary, follow up on previous tasks to ensure that code quality issues have been resolved or improvements have been successfully implemented.

'''
    parser = MDHeadingParser()
    root = parser.parse(md_text)
    walker = MDWalker(root)
    headings = walker.find_heading_nodes()
    headings = [ parser.render(h.node) for h in headings ]
    # headings = [ parser.reader_all_text(h) for h in headings ]
    print(headings)
    # heading_texts = util_find_top_heading_texts(parser, md_text)
    # print(heading_texts)    