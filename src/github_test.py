import requests


github_url = "https://github.com/CongSon01/UGE-RL_Ramp"

response = requests.get(
    github_url,
    headers={"User-Agent": "AI-Engineer-Task"}
)

print("Status:", response.status_code)

print()
print("Repository:", github_url)

# Check whether the paper title appears on the GitHub page
paper_title = "A Deep Reinforcement Learning Approach for Ramp Metering Based on Traffic Video Data"

if paper_title.lower() in response.text.lower():
    print("Paper title found in repository!")
else:
    print("Paper title NOT found in repository.")