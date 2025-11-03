import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { ScoreCard } from '../score-card/score-card';
import { SuggestionPanel } from '../suggestion-panel/suggestion-panel';

@Component({
  selector: 'app-resume-report-ai',
  imports: [ScoreCard, SuggestionPanel],
  templateUrl: './resume-report-ai.html',
  styleUrl: './resume-report-ai.css',
})
export class ResumeReportAIComponent {
  result: any = null;

  constructor() {
    this.result = window.history.state?.result ?? null;
  }
}
