import { Routes } from '@angular/router';
import { ResumeUpload } from './components/resume-upload/resume-upload';
import { ResumeReport } from './components/resume-report/resume-report';
import { ResumeReportAIComponent } from './components/resume-report-ai/resume-report-ai';

export const routes: Routes = [
  {
    path: '',
    redirectTo: '/upload',
    pathMatch: 'full'
  },
  {
    path: 'upload',
    component: ResumeUpload
  },
  {
    path: 'report',
    component: ResumeReport
  },
  {
    path: 'report-ai',
    component: ResumeReportAIComponent
  },
  {
    path: '**',
    redirectTo: '/upload'
  }
];
