import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root',
})
export class Resume {
  private readonly apiUrl = 'http://127.0.0.1:8000/api/resume/';

  constructor(private http: HttpClient) {}

  uploadResume(file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file, file.name);
    console.log(formData);
    return this.http.post<any>(`${this.apiUrl}analyze/`, formData);
  }
}
