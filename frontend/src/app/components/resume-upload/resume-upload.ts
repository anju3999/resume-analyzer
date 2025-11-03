import { Component, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Resume } from '../../core/services/resume';
import { ResumeAIService } from '../../core/services/resume-ai';

@Component({
  selector: 'app-resume-upload',
  imports: [],
  templateUrl: './resume-upload.html',
  styleUrl: './resume-upload.css',
})
export class ResumeUpload {
  fileName = signal<string | undefined>(undefined);
  errorMsg = signal<string | undefined>(undefined);
  isDragOver = signal(false);
  isScanning = signal(false);
  scanProgress = signal(0);
  file: File | undefined;

  result = signal<any | null>(null);

  engagingMessages = [
    'Fetching your data... ',
    'Analyzing your resume... ',
    'Looking for hidden talents... ',
    'Counting your achievements... ',
    'Checking for super skills... ',
    'Consulting the AI oracle... ',
    'Making your resume shine... ',
    'Finding your secret sauce... ',
    'Almost there, stay tuned! ',
    'Building your report... ',
    'Reviewing your experience... ',
    'Scanning for awesomeness... ',
    'Unleashing the robots... ',
    'Double-checking everything... ',
    'Finalizing your results... '
  ];
  engagingMessage = signal<string>(this.engagingMessages[0]);
  engagingInterval: any = null;

  constructor(
    private router: Router,
    private resumeService: Resume,
    private resumeAIService: ResumeAIService
  ) {}
  onUploadFileAI() {
    this.errorMsg.set(undefined);
    this.result.set(null);

    if (!this.file) {
      this.errorMsg.set('Please select a file to upload.');
      return;
    }

    if (this.file.type !== 'application/pdf') {
      this.errorMsg.set('Only PDF files are allowed.');
      return;
    }

    // Start scanning animation
    this.isScanning.set(true);
    this.scanProgress.set(0);

    // Start engaging message cycling
    let msgIndex = 0;
    this.engagingMessage.set(this.engagingMessages[msgIndex]);
    if (this.engagingInterval) clearInterval(this.engagingInterval);
    const normalDelay = 1200;
    const slowDelay = 2200;
    const lastFewStart = this.engagingMessages.length - 5;
    const showNextMessage = () => {
      msgIndex++;
      if (msgIndex < this.engagingMessages.length) {
        this.engagingMessage.set(this.engagingMessages[msgIndex]);
        let delay = (msgIndex >= lastFewStart) ? slowDelay : normalDelay;
        this.engagingInterval = setTimeout(showNextMessage, delay);
      } else {
        // Stay on the last message
        this.engagingMessage.set(this.engagingMessages[this.engagingMessages.length - 1]);
        this.engagingInterval = null;
      }
    };
    this.engagingInterval = setTimeout(showNextMessage, normalDelay);

    let progressInterval: any = null;
    const animateProgress = () => {
      progressInterval = setInterval(() => {
        let current = this.scanProgress();
        if (current < 80) {
          this.scanProgress.set(current + 10);
        }
      }, 150);
    };
    animateProgress();

    this.resumeAIService.uploadResumeAI(this.file).subscribe({
      next: (response) => {
        clearInterval(progressInterval);
        if (this.engagingInterval) {
          clearTimeout(this.engagingInterval);
          this.engagingInterval = null;
        }
        this.scanProgress.set(100);
        setTimeout(() => {
          this.isScanning.set(false);
          // Route to /report-ai and pass result data using router state
          this.router.navigate(['/report-ai'], { state: { result: response } });
        }, 500);
      },
      error: (err) => {
        clearInterval(progressInterval);
        if (this.engagingInterval) {
          clearTimeout(this.engagingInterval);
          this.engagingInterval = null;
        }
        this.isScanning.set(false);
        this.scanProgress.set(0);
        this.errorMsg.set('AI analysis failed. Please try again.');
      }
    });
  }


  onUploadFile() {
    this.errorMsg.set(undefined);
    this.result.set(null);

    if (!this.file) {
      this.errorMsg.set('Please select a file to upload.');
      return;
    }

    if (this.file.type !== 'application/pdf') {
      this.errorMsg.set('Only PDF files are allowed.');
      return;
    }

    // Start scanning animation
    this.isScanning.set(true);
    this.scanProgress.set(0);

    // Start engaging message cycling
    let msgIndex = 0;
    this.engagingMessage.set(this.engagingMessages[msgIndex]);
    if (this.engagingInterval) clearInterval(this.engagingInterval);
    this.engagingInterval = setInterval(() => {
      msgIndex = (msgIndex + 1) % this.engagingMessages.length;
      this.engagingMessage.set(this.engagingMessages[msgIndex]);
    }, 1200);

    let progressInterval: any = null;
    const animateProgress = () => {
      progressInterval = setInterval(() => {
        let current = this.scanProgress();
        if (current < 80) {
          this.scanProgress.set(current + 10);
        }
      }, 150);
    };
    animateProgress();

    this.resumeService.uploadResume(this.file).subscribe({
      next: (response) => {
        clearInterval(progressInterval);
        clearInterval(this.engagingInterval);
        this.scanProgress.set(100);
        setTimeout(() => {
          this.isScanning.set(false);
          // Route to /report and pass result data using router state
          this.router.navigate(['/report'], { state: { result: response } });
        }, 500);
      },
      error: (err) => {
        clearInterval(progressInterval);
        clearInterval(this.engagingInterval);
        this.isScanning.set(false);
        this.scanProgress.set(0);
        this.errorMsg.set('File upload failed. Please try again.');
      }
    });
  }

  onFileSelected(event: Event) {
    this.errorMsg.set(undefined);
    const input = event.target as HTMLInputElement;
    if (!input.files || input.files.length === 0) {
      this.fileName.set(undefined);
      this.file = undefined;
      return;
    }
  
    const file = input.files[0];
    if (file.type !== 'application/pdf') {
      this.errorMsg.set('Only PDF files are allowed.');
      this.fileName.set(undefined);
      this.file = undefined;
      input.value = '';
      return;
    }
  
    this.file = file;
    this.fileName.set(file.name);
  }

  onDragOver(event: DragEvent) {
    event.preventDefault();
    this.isDragOver.set(true);
  }

  onDragLeave(event: DragEvent) {
    event.preventDefault();
    this.isDragOver.set(false);
  }

  onFileDrop(event: DragEvent) {
    event.preventDefault();
    this.isDragOver.set(false);
    this.errorMsg.set(undefined);

    if (!event.dataTransfer || !event.dataTransfer.files || event.dataTransfer.files.length === 0) {
      this.fileName.set(undefined);
      this.file = undefined;
      return;
    }

    const file = event.dataTransfer.files[0];
    if (file.type !== 'application/pdf') {
      this.errorMsg.set('Only PDF files are allowed.');
      this.fileName.set(undefined);
      this.file = undefined;
      return;
    }

    this.file = file;
    this.fileName.set(file.name);
  }
}
