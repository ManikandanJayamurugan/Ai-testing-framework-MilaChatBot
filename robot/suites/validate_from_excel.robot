*** Settings ***
Documentation     Run Excel-driven validation using Python keywords.
Library           core.robot_keywords.AiTestingKeywords

Suite Setup       Configure Run

*** Variables ***
${EXCEL_FILE}     ${EMPTY}

*** Keywords ***
Configure Run
    # Optional: set ${EXCEL_FILE} via command line:
    # robot -v EXCEL_FILE:data/Sriya_RAG.xlsx -d results robot/suites/validate_from_excel.robot
    No Operation

*** Test Cases ***
Validate All Cases From Excel
    Run Cases From Excel    ${EXCEL_FILE}

