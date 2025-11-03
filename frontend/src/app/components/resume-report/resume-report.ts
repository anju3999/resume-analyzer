import { Component } from '@angular/core';
import { ScoreCard } from '../score-card/score-card';
import { SuggestionPanel } from '../suggestion-panel/suggestion-panel';
import { ResumeUpload } from '../resume-upload/resume-upload';

@Component({
  selector: 'app-resume-report',
  imports: [ScoreCard, SuggestionPanel],
  templateUrl: './resume-report.html',
  styleUrl: './resume-report.css',
})
export class ResumeReport {
  result: any = null;

  constructor() {
    // Use window.history.state for standalone components
    this.result = window.history.state?.result ?? null;
    console.log('Resume Report Result:', this.result);
    
  }
}
