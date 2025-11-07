from flask import Blueprint, render_template, session, redirect, url_for, request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import os

bp = Blueprint('routes', __name__)

# This allows us to use a plain HTTP callback
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

@bp.route('/')
def index():
    if 'credentials' not in session:
        return redirect('authorize')

    credentials = Credentials(**session['credentials'])
    calendar = build('calendar', 'v3', credentials=credentials)

    # Fetch events from the calendar
    events_result = calendar.events().list(calendarId='primary', timeMin='2024-01-01T00:00:00Z', maxResults=10, singleEvents=True, orderBy='startTime').execute()
    events = events_result.get('items', [])

    return render_template('index.html', events=events)

@bp.route('/authorize')
def authorize():
    flow = Flow.from_client_secrets_file(
        'client_secret.json',
        scopes=['https://www.googleapis.com/auth/calendar'],
        redirect_uri=url_for('routes.oauth2callback', _external=True)
    )

    authorization_url, state = flow.authorization_url(access_type='offline', include_granted_scopes='true')

    session['state'] = state
    return redirect(authorization_url)

@bp.route('/oauth2callback')
def oauth2callback():
    state = session['state']
    flow = Flow.from_client_secrets_file(
        'client_secret.json',
        scopes=['https://www.googleapis.com/auth/calendar'],
        state=state,
        redirect_uri=url_for('routes.oauth2callback', _external=True)
    )

    authorization_response = request.url
    flow.fetch_token(authorization_response=authorization_response)

    credentials = flow.credentials
    session['credentials'] = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }

    return redirect(url_for('routes.index'))

@bp.route('/clear')
def clear():
    if 'credentials' in session:
        del session['credentials']
    return redirect(url_for('routes.index'))
