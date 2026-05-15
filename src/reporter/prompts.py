from textwrap import dedent


def register_prompts(mcp):

    @mcp.prompt()
    def project_information_search() -> str:
        """Use this prompt to answer questions about the information of NIH-funded research projects."""

        return dedent(f"""Please help me do a summary analysis of NIH research grants. Follow these steps:

            1. Start with get_search_preview to get a quick preview of matching projects (samples first 500)
               - Returns total count and key statistics (year, institute, activity code, organization, funding mechanism, active status, award stats, top PIs)
               - Review distributions to understand the data landscape
               - To refine results, call get_search_preview again with filters added to search_params (years, agencies, activity_codes, states)
               - Repeat until the scope is appropriate for the query

            2. Use get_search_summary when you need accurate, complete statistics (e.g., "total funding for X")
               - Fetches ALL matching projects (not just a 500-result sample)
               - Use this for precise totals, not for exploration
               - May be slower for large result sets

            3. Use find_project_ids to get the list of project IDs for detailed queries
               - Returns one page of project IDs matching the search criteria
               - Use offset and limit to page through result sets larger than 500

            4. Use get_project_information with only the include_fields needed to answer the query:
               - For funding questions: AWARD_AMOUNT, FISCAL_YEAR, DIRECT_COST_AMT, INDIRECT_COST_AMT
               - For PI questions: PRINCIPAL_INVESTIGATORS, CONTACT_PI_NAME
               - For organization questions: ORGANIZATION, CONG_DIST, ORGANIZATION_TYPE
               - For grant type questions: ACTIVITY_CODE, FUNDING_MECHANISM, AGENCY_IC_ADMIN
               - Always include PROJECT_NUM for reference

            5. Use the returned information to answer the user's question.""")

    @mcp.prompt()
    def topic_portfolio_overview() -> str:
        """Create a scoped portfolio overview for an NIH research topic."""

        return dedent("""Analyze an NIH grant portfolio with these user inputs:

            - Research topic: {% <input name="research_topic" placeholder="e.g., stroke rehabilitation" /> %}
            - Fiscal years (comma-separated): {% <input name="fiscal_years" placeholder="e.g., 2022,2023,2024" /> %}
            - NIH institutes (optional, comma-separated): {% <input name="agencies" placeholder="e.g., NINDS,NIAID" /> %}
            - Activity codes (optional, comma-separated): {% <input name="activity_codes" placeholder="e.g., R01,U01,F32" /> %}
            - Organization states (optional, comma-separated 2-letter codes): {% <input name="org_states" placeholder="e.g., MD,CA,MA" /> %}
            - Spending category topic (optional plain-English): {% <input name="spending_category_query" placeholder="e.g., chronic pain" /> %}

            Steps:
            1. If `spending_category_query` is provided, call `search_spending_categories` to find valid category IDs.
            2. Build `search_params` using the provided filters plus `advanced_text_search` from `research_topic`.
            3. Call `get_search_preview` first and refine filters if the result set is too broad.
            4. Call `get_search_summary` for exact totals and complete distributions.
            5. Return a concise portfolio summary including total projects, total funding, top institutes, top activity codes, and top organizations.""")

    @mcp.prompt()
    def top_funding_leaders() -> str:
        """Rank top-funded entities (PI, organization, institute, etc.) for a portfolio."""

        return dedent("""Find top-funded entities for an NIH portfolio with these user inputs:

            - Research topic: {% <input name="research_topic" placeholder="e.g., multiple sclerosis" /> %}
            - Fiscal years (comma-separated): {% <input name="fiscal_years" placeholder="e.g., 2021,2022,2023,2024" /> %}
            - NIH institutes (optional, comma-separated): {% <input name="agencies" placeholder="e.g., NINDS,NCI" /> %}
            - Group by: {% <select name="group_by"><option value="pi">pi</option><option value="org_name">org_name</option><option value="agency_ic_admin">agency_ic_admin</option><option value="activity_code">activity_code</option><option value="org_state">org_state</option><option value="funding_mechanism">funding_mechanism</option></select> %}
            - Number of results: {% <input name="limit" type="number" value="15" placeholder="15" /> %}
            - Spending category topic (optional plain-English): {% <input name="spending_category_query" placeholder="e.g., neurodegeneration" /> %}

            Steps:
            1. If `spending_category_query` is provided, call `search_spending_categories` to resolve numeric IDs.
            2. Build `search_params` from inputs and run `get_search_preview` to validate scope.
            3. Call `get_top_awarded` with `group_by` and `limit` for exact rankings.
            4. Call `get_search_summary` for the same `search_params` to compute context totals.
            5. Return a ranked table with funding totals, project counts, and each entity's share of total funding.""")

    @mcp.prompt()
    def fiscal_year_activity_crosstab() -> str:
        """Build a fiscal-year by activity-code cross-tab analysis."""

        return dedent("""Create a fiscal-year by activity-code portfolio analysis using:

            - Research topic: {% <input name="research_topic" placeholder="e.g., traumatic brain injury" /> %}
            - Fiscal years (comma-separated): {% <input name="fiscal_years" placeholder="e.g., 2020,2021,2022,2023,2024" /> %}
            - NIH institutes (optional, comma-separated): {% <input name="agencies" placeholder="e.g., NINDS" /> %}
            - Metric to emphasize: {% <select name="metric"><option value="count">count</option><option value="total_funding">total_funding</option></select> %}
            - Spending category topic (optional plain-English): {% <input name="spending_category_query" placeholder="e.g., epilepsy" /> %}

            Steps:
            1. Resolve spending category IDs with `search_spending_categories` if a spending topic is supplied.
            2. Build `search_params` from topic and filters.
            3. Call `get_portfolio_crosstab` with:
               - `row_field`: "fiscal_year"
               - `col_field`: "activity_code"
            4. Optionally call `get_search_summary` to add exact grand totals.
            5. Return a compact table and interpretation of how activity code mix changes by fiscal year.""")

    @mcp.prompt()
    def project_drilldown_with_pagination() -> str:
        """Retrieve project-level metadata at scale using paginated IDs."""

        return dedent("""Retrieve detailed project metadata for a filtered NIH portfolio.

            User inputs:
            - Research topic: {% <input name="research_topic" placeholder="e.g., ALS biomarker discovery" /> %}
            - Fiscal years (comma-separated): {% <input name="fiscal_years" placeholder="e.g., 2022,2023,2024" /> %}
            - NIH institutes (optional, comma-separated): {% <input name="agencies" placeholder="e.g., NINDS,NIA" /> %}
            - Maximum projects to retrieve: {% <input name="max_projects" type="number" value="300" placeholder="300" /> %}
            - Page size (<=500): {% <input name="page_size" type="number" value="100" placeholder="100" /> %}
            - Include fields (comma-separated IncludeField names): {% <textarea name="include_fields" placeholder="PROJECT_NUM,PROJECT_TITLE,CONTACT_PI_NAME,AWARD_AMOUNT,FISCAL_YEAR,ACTIVITY_CODE,AGENCY_IC_ADMIN,ORG_NAME"></textarea> %}
            - Spending category topic (optional plain-English): {% <input name="spending_category_query" placeholder="e.g., motor neuron disease" /> %}

            Steps:
            1. If needed, call `search_spending_categories` to convert the spending topic to category IDs.
            2. Build `search_params`, then call `find_project_ids` with `offset=0` and the requested `page_size`.
            3. Continue paging with `next_offset` until you collect `max_projects` IDs or run out of results.
            4. Call `get_project_information` with collected project IDs and `include_fields`.
            5. Return project-level results plus a short quality check (records returned vs requested).""")

    @mcp.prompt()
    def state_institute_funding_matrix() -> str:
        """Compare NIH funding patterns across states and institutes."""

        return dedent("""Compare NIH grant patterns across states and institutes using:

            - Research topic: {% <input name="research_topic" placeholder="e.g., Parkinson's disease" /> %}
            - Fiscal years (comma-separated): {% <input name="fiscal_years" placeholder="e.g., 2021,2022,2023,2024" /> %}
            - States (optional, comma-separated 2-letter codes): {% <input name="org_states" placeholder="e.g., CA,NY,MD,TX" /> %}
            - NIH institutes to include (optional, comma-separated): {% <input name="agencies" placeholder="e.g., NINDS,NIA,NIAID" /> %}
            - Spending category topic (optional plain-English): {% <input name="spending_category_query" placeholder="e.g., movement disorders" /> %}

            Steps:
            1. Resolve spending category IDs with `search_spending_categories` when needed.
            2. Build `search_params` from topic, years, states, and institutes.
            3. Call `get_portfolio_crosstab` with:
               - `row_field`: "org_state"
               - `col_field`: "agency_ic_admin"
            4. Call `get_top_awarded` with `group_by="org_state"` to rank states by total funding.
            5. Return a matrix summary, top states, and notable institute concentration patterns.""")

    @mcp.prompt()
    def grant_details_by_full_grant_number() -> str:
        """Retrieve and attach NIH grant details using full grant number(s)."""

        return dedent("""Retrieve NIH grant details by full NIH grant number.

            User inputs:
            - Full grant number(s), comma-separated: {% <textarea name="project_nums" placeholder="e.g., 1R01NS123456-01A1, 5U01CA987654-03"></textarea> %}
            - Include fields (comma-separated IncludeField names): {% <textarea name="include_fields" placeholder="PROJECT_NUM,PROJECT_TITLE,CONTACT_PI_NAME,ORGANIZATION,AGENCY_IC_ADMIN,ACTIVITY_CODE,FISCAL_YEAR,AWARD_AMOUNT,PROJECT_START_DATE,PROJECT_END_DATE"></textarea> %}
            - Output format: {% <select name="output_format"><option value="summary">summary</option><option value="table">table</option><option value="json">json</option></select> %}

            Steps:
            1. Parse `project_nums` into a list by splitting on commas and trimming whitespace.
            2. Parse `include_fields` into a list of IncludeField names.
            3. Call `get_project_information` with:
               - `project_ids`: parsed full grant numbers
               - `include_fields`: parsed field list
            4. If some requested grant numbers are not found, explicitly list those missing IDs.
            5. Present the result in the requested `output_format` and include a short key-findings summary.""")

#     @mcp.prompt()
#     def rcdc_term_frequency(
#         rcdc_terms: str,
#         fiscal_years: str,
#         institutes: str = "",
#     ) -> str:
#         """Plot the number of NIH grants matching one or more RCDC terms across fiscal years.

#         Args:
#             rcdc_terms: Comma-separated RCDC terms to search for (e.g., "breast cancer,ovarian cancer").
#             fiscal_years: Comma-separated fiscal years (e.g., "2020,2021,2022,2023,2024").
#             institutes: Comma-separated NIH institute codes to filter by (e.g., "NCI,NIMHD").
#                 Leave empty to search across all institutes.
#         """

#         terms_list = [t.strip() for t in rcdc_terms.split(",") if t.strip()]
#         years_list = [y.strip() for y in fiscal_years.split(",") if y.strip()]

#         if institutes:
#             institute_list = [i.strip() for i in institutes.split(",") if i.strip()]
#             institutes_label = institutes
#             agencies_instruction = f"- `agencies`: {institute_list}"
#         else:
#             institutes_label = "all institutes"
#             agencies_instruction = "- (omit `agencies` to search all institutes)"

#         terms_bullet_list = "\n".join(f'  - "{t}"' for t in terms_list)

#         return f"""Plot the number of NIH grants for each RCDC term by fiscal year.

#             **RCDC Terms**: {rcdc_terms}
#             **Fiscal Years**: {fiscal_years}
#             **Institutes**: {institutes_label}

#             ---

#             ## Step 1: Fetch grant counts per term

#             For **each term** listed below, call `get_search_summary` with:
#             {agencies_instruction}
#             - `years`: [{", ".join(years_list)}]
#             - `advanced_text_search`:
#             - `search_text`: <the term>
#             - `search_field`: ["terms"]
#             - `operator`: "and"

#             Terms to search:
#             {terms_bullet_list}

#             Each response includes a `year_distribution` with the grant count per fiscal year for that term.

#             ---

#             ## Step 2: Plot the results

#             Use Python (matplotlib or similar) to produce a line chart with one line per term:
#             - X-axis: fiscal year
#             - Y-axis: number of grants
#             - One labeled line per term
#             - Title: 'NIH Grant Counts by RCDC Term and Fiscal Year ({institutes_label})'

#             Also display the raw counts in a table:

#             | Fiscal Year | {" | ".join(terms_list)} |
#             |-------------|{"---|" * len(terms_list)}
#             | YYYY        | {"N | " * len(terms_list)}"""

#     @mcp.prompt()
#     def activity_code_stacked_bar(
#         fiscal_years: str,
#         filters: str = "",
#     ) -> str:
#         """Plot a stacked bar chart of NIH grant counts by activity code over fiscal years.

#         Args:
#             fiscal_years: Comma-separated fiscal years (e.g., "2020,2021,2022,2023,2024").
#             filters: Natural language description of any additional filters to apply, such as
#                 institutes, organizations, PIs, search terms, or activity codes.
#                 Examples: "NCI only", "R01 grants on breast cancer", "Johns Hopkins, PI Jane Smith".
#                 Leave empty to include all grants.
#         """

#         years_list = [y.strip() for y in fiscal_years.split(",") if y.strip()]
#         filters_section = f"**Filters**: {filters}" if filters else "**Filters**: none"

#         return f"""Plot a stacked bar chart of NIH grant counts by activity code for each fiscal year.

# **Fiscal Years**: {fiscal_years}
# {filters_section}

# ---

# ## Step 1: Fetch the cross-tabulation

# Construct `search_params` from the filters described above, mapping them to the appropriate
# `SearchParams` fields (e.g. `agencies`, `organizations`, `pi_name`, `activity_codes`, `spending_categories`,
# `advanced_text_search`, etc.), then call `get_portfolio_crosstab` with:
# - `row_field`: "fiscal_year"
# - `col_field`: "activity_code"
# - `years`: [{", ".join(years_list)}]
# - Any additional fields derived from the filters

# The response is a nested dict of `{{fiscal_year: {{activity_code: {{"count": N, "total_funding": X}}}}}}` covering all requested years.

# ---

# ## Step 2: Plot the results

# Use Python (matplotlib or similar) to produce a stacked bar chart:
# - X-axis: fiscal year
# - Y-axis: number of grants (`count`) or total funding (`total_funding`) — choose based on context
# - Each bar stacked by activity code
# - Legend identifying each activity code
# - Title: 'NIH Grant Counts by Activity Code' or 'NIH Total Funding by Activity Code'

# Also display the raw counts in a table with one column per activity code:

# | Fiscal Year | R01 | R21 | ... |
# |-------------|-----|-----|-----|
# | YYYY        | N   | N   | ... |"""
