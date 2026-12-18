import re

class CommitPatchParser : 

    def find_changed_lines(self, patch_str : str) : 
        ptn = r'^[\+\-].*'
        return re.findall(ptn, patch_str, re.M)

    def find_unchanged_lines(self, patch_str : str) : 
        ptn = r'^ (.*)$'
        return re.findall(ptn, patch_str, re.M)

if __name__ == '__main__' : 
    patch_str = '''@@ -30,5 +30,16 @@
    "enableAllProjectMcpServers": true,
    "env": {
        "BASH_MAX_TIMEOUT_MS": "1800000"
    +  },
    +  "extraKnownMarketplaces": {
    +    "nx-claude-plugins": {
    +      "source": {
    +        "source": "github",
    +        "repo": "nrwl/nx-ai-agents-config"
    +      }
    +    }
    +  },
    +  "enabledPlugins": {
    +    "nx@nx-claude-plugins": true
    }
    }
    '''
    parser = CommitPatchParser() 
    changed_lines = parser.find_changed_lines(patch_str)
    print(changed_lines)

    unchanged_lines = parser.find_unchanged_lines(patch_str)
    print(unchanged_lines)

