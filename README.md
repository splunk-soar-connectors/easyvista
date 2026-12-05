# EasyVista ITSM for Splunk SOAR

Publisher: Ali Zemour <br>
Connector Version: 1.0.1 <br>
Product Vendor: EasyVista <br>
Product Name: EasyVista Service Manager <br>
Minimum Product Version: 6.4.0

Create, read, update, comment, close and search EasyVista Service Manager tickets (incidents and requests) from Splunk SOAR playbooks through the EasyVista REST API v1. Answers idea PPSID-I-420.

### Configuration variables

This table lists the configuration variables required to operate EasyVista ITSM for Splunk SOAR. These variables are specified when configuring a EasyVista Service Manager asset in Splunk SOAR.

VARIABLE | REQUIRED | TYPE | DESCRIPTION
-------- | -------- | ---- | -----------
**base_url** | required | string | EasyVista server URL, e.g. https://servicedesk.example.com |
**account** | required | string | REST API account number (e.g. 50005) |
**api_token** | optional | password | API bearer token (leave empty to use user name and password) |
**username** | optional | string | User name (basic authentication) |
**password** | optional | password | Password (basic authentication) |
**verify_server_cert** | optional | boolean | Verify the server certificate |

### Supported Actions

[test connectivity](#action-test-connectivity) - Validate the asset configuration by listing one ticket <br>
[create ticket](#action-create-ticket) - Create an incident or request <br>
[get ticket](#action-get-ticket) - Get a ticket by RFC number <br>
[update ticket](#action-update-ticket) - Update fields of a ticket and/or add a comment <br>
[close ticket](#action-close-ticket) - Close a ticket <br>
[list tickets](#action-list-tickets) - Search tickets

## action: 'test connectivity'

Validate the asset configuration by listing one ticket

Type: **test** <br>
Read only: **True**

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failed |
action_result.message | string | | |
action_result.summary | string | | |
summary.total_objects | numeric | | |
summary.total_objects_successful | numeric | | |

## action: 'create ticket'

Create an incident or request

Type: **generic** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**catalog_code** | required | Catalog code of the incident or request type | string | |
**title** | required | Title | string | |
**description** | optional | Description (HTML or text) | string | |
**requestor_mail** | optional | Requestor e-mail | string | `email` |
**urgency_id** | optional | Urgency id | string | |
**severity_id** | optional | Severity id | string | |
**external_reference** | optional | External reference, e.g. the SOAR container id | string | |
**fields** | optional | Extra fields as a JSON object, e.g. {"Location_Code": "PAR"} | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failed |
action_result.message | string | | |
action_result.parameter.catalog_code | string | | |
action_result.parameter.title | string | | |
action_result.parameter.description | string | | |
action_result.parameter.requestor_mail | string | `email` | |
action_result.parameter.urgency_id | string | | |
action_result.parameter.severity_id | string | | |
action_result.parameter.external_reference | string | | |
action_result.parameter.fields | string | | |
action_result.data.\*.rfc_number | string | `easyvista ticket id` | |
action_result.data.\*.href | string | `url` | |
action_result.summary.ticket_id | string | | |
action_result.summary | string | | |
summary.total_objects | numeric | | |
summary.total_objects_successful | numeric | | |

## action: 'get ticket'

Get a ticket by RFC number

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**rfc_number** | required | Ticket number (e.g. I261205_000042) | string | `easyvista ticket id` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failed |
action_result.message | string | | |
action_result.parameter.rfc_number | string | `easyvista ticket id` | |
action_result.data.\*.RFC_NUMBER | string | `easyvista ticket id` | |
action_result.data.\*.STATUS.STATUS_EN | string | | |
action_result.data.\*.DESCRIPTION | string | | |
action_result.data.\*.SUBMIT_DATE_UT | string | | |
action_result.summary.status | string | | |
action_result.summary | string | | |
summary.total_objects | numeric | | |
summary.total_objects_successful | numeric | | |

## action: 'update ticket'

Update fields of a ticket and/or add a comment

Type: **generic** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**rfc_number** | required | Ticket number | string | `easyvista ticket id` |
**comment** | optional | Comment to add | string | |
**fields** | optional | Fields to update as a JSON object | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failed |
action_result.message | string | | |
action_result.parameter.rfc_number | string | `easyvista ticket id` | |
action_result.parameter.comment | string | | |
action_result.parameter.fields | string | | |
action_result.data.\*.rfc_number | string | `easyvista ticket id` | |
action_result.summary | string | | |
summary.total_objects | numeric | | |
summary.total_objects_successful | numeric | | |

## action: 'close ticket'

Close a ticket

Type: **correct** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**rfc_number** | required | Ticket number | string | `easyvista ticket id` |
**comment** | optional | Closing comment | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failed |
action_result.message | string | | |
action_result.parameter.rfc_number | string | `easyvista ticket id` | |
action_result.parameter.comment | string | | |
action_result.data.\*.rfc_number | string | `easyvista ticket id` | |
action_result.summary | string | | |
summary.total_objects | numeric | | |
summary.total_objects_successful | numeric | | |

## action: 'list tickets'

Search tickets

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**search** | optional | EasyVista search filter, e.g. rfc_number:I26\* or submit_date_ut:last_week | string | |
**fields** | optional | Comma-separated fields to return | string | |
**max_rows** | optional | Maximum tickets (1-1000) | numeric | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failed |
action_result.message | string | | |
action_result.parameter.search | string | | |
action_result.parameter.fields | string | | |
action_result.parameter.max_rows | numeric | | |
action_result.data.\*.RFC_NUMBER | string | `easyvista ticket id` | |
action_result.data.\*.HREF | string | `url` | |
action_result.summary.total_tickets | numeric | | |
action_result.summary | string | | |
summary.total_objects | numeric | | |
summary.total_objects_successful | numeric | | |

______________________________________________________________________

Auto-generated Splunk SOAR Connector documentation.

Copyright 2026 Splunk Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and limitations under the License.
